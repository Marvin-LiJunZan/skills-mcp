"""Mock a scoped WeFlow Lite v1 application. Never connect to the user's service."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import inbox
import provider
import recent
import weflow

TOKEN = 'test-only-0123456789'
SAMPLE = 1797000000000
URL = 'https://mp.weixin.qq.com/s/example'


def item(n, body='测试', chat='sample', direction=1):
    return dict(id=str(n), sentAtUnixMs=str(SAMPLE + n * 1000), conversationId=chat, kind='text',
                senderId=chat if direction == 1 else 'self', direction=direction, text=body)


def page(op, items, cursor=''):
    return dict(schema='weflow-lite.integration.result.v1', operation=op,
                data=dict(items=items, nextCursor=cursor))


class TestWeFlowLite(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        directory = patch.dict(os.environ, {'LOCALAPPDATA': str(self.home), 'WEFLOW_TOKEN': ''})
        directory.start()
        self.addCleanup(directory.stop)
        self.api = weflow.Lite(17870, TOKEN)

    def test_context_recheck_then_recovery(self):
        transient = SimpleNamespace(status_code=409, json=lambda: {
            'error': {'code': 'ACCOUNT_CONTEXT_CHANGED'}})
        unavailable = SimpleNamespace(status_code=200, json=lambda: {
            'version': '1', 'capabilities': [dict(operation=op, available=False,
                reason='ACCOUNT_CONTEXT_CHANGED') for op in weflow.ACTIONS]})
        good = SimpleNamespace(status_code=200, json=lambda: {
            'version': '1', 'capabilities': [dict(operation=op, available=True)
                for op in weflow.ACTIONS]})
        with patch.object(self.api.session, 'get', side_effect=[transient, unavailable, good]) as get, \
                patch.object(weflow.time, 'sleep') as sleep:
            self.assertTrue(self.api.check())
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [2, 5])
        self.assertEqual([call.args[0] for call in get.call_args_list],
                         [self.api.base + 'capabilities'] * 3)

    def test_unconfirmed_context_is_bounded_and_neutral(self):
        with patch.object(self.api, '_request', side_effect=weflow.AccountContextUnavailable) as get, \
                patch.object(weflow.time, 'sleep') as sleep:
            with self.assertRaises(weflow.AccountContextUnavailable) as err:
                self.api.check()
        self.assertEqual((get.call_count, sleep.call_count), (3, 2))
        self.assertIn('ACCOUNT_CONTEXT_CHANGED', str(err.exception))
        self.assertNotRegex(str(err.exception), '账号发生变化|切换|切回|重新授权')

    def test_permission_denial_and_query_are_not_retried(self):
        denied = {'version': '1', 'capabilities': [
            dict(operation=weflow.ACTIONS[0], available=False, reason='ACCOUNT_CONTEXT_CHANGED'),
            dict(operation=weflow.ACTIONS[1], available=False, reason='SCOPE_DENIED')]}
        with patch.object(self.api, '_request', return_value=denied) as get, \
                patch.object(weflow.time, 'sleep') as sleep:
            with self.assertRaisesRegex(ValueError, '授权范围'):
                self.api.check()
            self.assertEqual(get.call_count, 1)
            sleep.assert_not_called()
        failure = SimpleNamespace(status_code=409, json=lambda: {
            'error': {'code': 'ACCOUNT_CONTEXT_CHANGED'}})
        with patch.object(self.api.session, 'post', return_value=failure) as post:
            with self.assertRaises(weflow.AccountContextUnavailable):
                self.api.interval('sample', 10, SAMPLE)
            self.assertEqual(post.call_count, 1)

    def test_scoped_loopback(self):
        seen = []
        class Stub(BaseHTTPRequestHandler):
            def log_message(self, *unused):
                pass

            def answer(self, code, data):
                self.send_response(code)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(data).encode())

            def do_GET(self):
                authorized = self.headers.get('Authorization') == 'Bearer ' + TOKEN
                seen.append((self.path, authorized))
                if not authorized:
                    self.answer(401, {'error': {'code': 'UNAUTHORIZED'}})
                    return
                self.answer(200, {'version': '1', 'capabilities': [
                    dict(operation=op, available=True) for op in weflow.ACTIONS]})

            def do_POST(self):
                if self.headers.get('Authorization') != 'Bearer ' + TOKEN:
                    self.answer(401, {'error': {'code': 'UNAUTHORIZED'}})
                    return
                request = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                op, args = request['operation'], request['input']
                seen.append((self.path, op, args))
                if op == 'conversations.list':
                    if 'cursor' not in args:
                        self.answer(200, page(op, [dict(id='wrong', displayName='示例甲2')], 'pageTwo'))
                    else:
                        self.answer(200, page(op, [dict(id='sample', displayName='示例甲')]))
                elif op == 'messages.list':
                    self.answer(200, page(op, [item(0), item(1, '确认', direction=2)]))
                else:
                    self.answer(403, {'error': {'code': 'SCOPE_DENIED'}})

        server = HTTPServer(('127.0.0.1', 0), Stub)
        self.addCleanup(server.server_close)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.shutdown)
        port = server.server_port
        out = io.StringIO()
        with patch.object(sys.stdin, 'isatty', return_value=True), \
                patch.object(weflow.getpass, 'getpass', return_value=TOKEN), \
                patch.object(weflow, 'save') as save, contextlib.redirect_stdout(out):
            setup = weflow.connect(port)
        self.assertNotIn(TOKEN, repr(setup) + out.getvalue())
        save.assert_called_once_with(port, TOKEN)
        self.assertEqual(seen, [('/v1/capabilities', False), ('/v1/capabilities', True)])
        with patch.object(weflow, 'load', return_value=(port, TOKEN)):
            state = inbox.execute(SimpleNamespace(action='status', home=self.home, port=None))
            self.assertTrue(state['permissions_verified'])
            self.assertNotIn(TOKEN, repr(state))
            self.assertEqual(len(seen), 3)
            self.assertFalse(provider.LocalAPI(5031).session.headers.get('Authorization'))
            api = provider.LocalAPI()
            start, end = SAMPLE // 1000 - 2, SAMPLE // 1000 + 3
            import datetime as dt
            fmt = lambda t: dt.datetime.fromtimestamp(t).isoformat(' ')
            pair, rows, files, notes = api.read('示例甲', dict(since=fmt(start), until=fmt(end)), 100, self.home)
            self.assertEqual((pair, [r['sender'] for r in rows], files, notes),
                             (('sample', '示例甲'), ['示例甲', '我'], [], []))
            self.assertEqual(seen[-1], ('/v1/query', 'messages.list', dict(
                conversationId='sample', startTimeUnixMs=start * 1000, endTimeUnixMs=end * 1000 + 999, limit=100)))
            self.assertEqual([entry[1] for entry in seen[3:]],
                             ['conversations.list', 'conversations.list', 'messages.list'])

    @unittest.skipUnless(sys.platform == 'win32', 'DPAPI requires Windows')
    def test_encrypted_storage(self):
        weflow.save(17870, TOKEN)
        self.assertNotIn(TOKEN.encode(), weflow.config_path().read_bytes())
        self.assertEqual(weflow.load(), (17870, TOKEN))
        weflow.config_path().write_bytes(b'broken')
        with self.assertRaisesRegex(ValueError, '重新运行'):
            weflow.load()

    def test_denied_or_locked_never_saves(self):
        for states, explanation in [
            ([], '消息分页'),
            ([dict(operation=op, available=False, reason='APPLICATION_LOCKED') for op in weflow.ACTIONS], '解锁')]:
            with patch.object(weflow.Lite, 'probe', return_value=True), \
                    patch.object(weflow.Lite, '_request', return_value={'version': '1', 'capabilities': states}), \
                    patch.object(sys.stdin, 'isatty', return_value=True), \
                    patch.object(weflow.getpass, 'getpass', return_value=TOKEN), \
                    patch.object(weflow, 'save') as save, contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError, explanation):
                    weflow.connect()
                save.assert_not_called()

    def test_probe_rejects_different_service(self):
        fake = SimpleNamespace(status_code=302, json=lambda: {'error': {'code': 'SOMETHING_ELSE', 'detail': TOKEN}})
        with patch('requests.Session.get', return_value=fake) as get, patch('getpass.getpass') as ask:
            with self.assertRaises(ValueError) as exc:
                weflow.connect()
            self.assertNotIn(TOKEN, str(exc.exception))
            self.assertFalse(get.call_args.kwargs['allow_redirects'])
            ask.assert_not_called()

    def test_fail_closed(self):
        for bad in (item(2, chat='wrong'), item(60)):
            with patch.object(self.api, '_request', return_value=page('messages.list', [bad])):
                with self.assertRaisesRegex(ValueError, '不匹配'):
                    self.api.interval('sample', 50, SAMPLE, SAMPLE + 10000)
        with patch.object(self.api, '_request', return_value=page('conversations.list', [], 'repeat')):
            with self.assertRaisesRegex(ValueError, '翻页'):
                self.api.sessions('示例')

    def test_same_name_on_second_page(self):
        pages = [page('conversations.list', [dict(id='A', displayName='同名')], 'two'),
                 page('conversations.list', [dict(id='B', displayName='同名')])]
        with patch.object(self.api, '_request', side_effect=pages):
            with self.assertRaisesRegex(ValueError, '同名'):
                provider.resolve(self.api.sessions('同名')['sessions'], '同名')

    def test_find_names_uses_only_conversation_metadata(self):
        pages = [page('conversations.list', [dict(displayName='测试_项目'), dict(displayName='无关')], 'p2'),
                 page('conversations.list', [dict(displayName='甲方 经理')])]
        with patch.object(self.api, '_request', side_effect=pages) as post:
            results = self.api.find_names(['测试项目', '甲方'])
            self.assertEqual([x['matches'] for x in results], [['测试_项目'], ['甲方 经理']])
            self.assertTrue(all(c.args[0]['operation']=='conversations.list' for c in post.call_args_list))
            with self.assertRaises(ValueError):
                self.api.find_names(['_'])
        many = [dict(displayName='测试' + str(n)) for n in range(7)]
        with patch.object(self.api, '_request', return_value=page('conversations.list', many)):
            self.assertEqual(self.api.find_names(['测试'])[0]['matches'], [])
        with patch.object(self.api, '_request', return_value=page('conversations.list', many + [dict(displayName='测试')])):
            self.assertEqual(self.api.find_names(['测试'])[0]['matches'], ['测试'])

    def test_paged_range_and_latest(self):
        pages = [page('messages.list', [item(i) for i in range(200)], 'two'),
                 page('messages.list', [item(201)])]
        with patch.object(self.api, '_request', side_effect=pages) as post:
            result = self.api.messages('sample', 400, SAMPLE // 1000)
        self.assertEqual(len(result['messages']), 201)
        self.assertEqual(post.call_args_list[1].args[0]['input'],
                         dict(post.call_args_list[0].args[0]['input'], cursor='two'))
        self.assertFalse(result['hasMore'])
        with patch.object(self.api, '_request', return_value=page('messages.list', [item(0)], 'two')), \
                patch.object(weflow.time, 'time', return_value=SAMPLE // 1000 + 10):
            with self.assertRaisesRegex(ValueError, '最新'):
                self.api.messages('sample', 1)

    def test_recent_oldest_first(self):
        pages = [page('conversations.list', [dict(id='sample', displayName='示例群')]),
                 page('messages.list', [item(0, URL + 'A'), item(1, URL + 'B'), item(2, URL + 'C')])]
        with patch.object(weflow, 'load', return_value=(17870, TOKEN)), \
                patch.object(weflow.Lite, '_request', side_effect=pages) as post, \
                patch.object(weflow.time, 'time', return_value=SAMPLE // 1000 + 10):
            _, _, _, rows, warnings = recent.read('示例群', 2, source='weflow')
            self.assertEqual([x['text'] for x in rows], [URL + 'C', URL + 'B'])
            self.assertEqual(warnings, [])
            self.assertEqual(post.call_count, 2)


if __name__ == '__main__':
    unittest.main()
