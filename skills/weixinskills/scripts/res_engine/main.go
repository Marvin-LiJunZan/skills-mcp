// weixinskills adapter for the Apache-2.0 res-downloader file engine.
// The caller supplies a fresh working directory. No user configuration is loaded.
package main

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/url"
	"os"
	"regexp"
	"strconv"
	"strings"
	"time"
)

const engine = "res-downloader/3.1.3"

type request struct {
	URL   string
	Limit int64
}

func allowed(raw string, test bool) bool {
	u, err := url.Parse(raw)
	if err != nil || u.User != nil || u.Fragment != "" || strings.Contains(raw, "\\") || u.Opaque != "" {
		return false
	}
	if test {
		port, err := strconv.Atoi(u.Port())
		return err == nil && port >= 1024 && port <= 65535 && u.Scheme == "http" && u.Hostname() == "127.0.0.1" &&
			u.RawQuery == "" && regexp.MustCompile("^/[0-9a-f]{32}/(clip[.]mp4|vod[0-9]+[.]ts)$").MatchString(u.EscapedPath())
	}
	if u.Scheme != "https" || (u.Port() != "" && u.Port() != "443") {
		return false
	}
	host := strings.ToLower(u.Hostname())
	for _, suffix := range []string{"qpic.cn", "qlogo.cn", "wxapp.tc.qq.com", "video.qq.com", "v.qq.com", "gtimg.com", "res.wx.qq.com", "weixin.qq.com", "wx.qq.com"} {
		if host == suffix || strings.HasSuffix(host, "."+suffix) {
			return true
		}
	}
	return false
}

func run() error {
	var req request
	if err := json.NewDecoder(io.LimitReader(os.Stdin, 65536)).Decode(&req); err != nil {
		return err
	}
	sample := len(os.Args) == 2 && os.Args[1] == "--self-test"
	if req.Limit <= 0 || req.Limit > 512<<20 || !allowed(req.URL, sample) {
		return fmt.Errorf("invalid input")
	}
	fd := NewFileDownloader(req.URL, "media.part", 4, map[string]string{
		"Referer": "https://mp.weixin.qq.com/", "User-Agent": "Mozilla/5.0", "Accept-Encoding": "identity",
	})
	defer fd.cancelFunc()
	ctx, cancel := context.WithTimeout(fd.ctx, 230*time.Second)
	defer cancel()
	fd.ctx = ctx
	fd.Limit = req.Limit
	if err := fd.Start(); err != nil {
		return err
	}
	return json.NewEncoder(os.Stdout).Encode(map[string]any{
		"engine": engine, "bytes": fd.TotalSize, "parts": len(fd.DownloadTaskList),
	})
}

func main() {
	if err := run(); err != nil {
		// Avoid logging URL query strings, cookies or local paths.
		fmt.Fprintln(os.Stderr, "res-downloader transfer failed")
		os.Exit(1)
	}
}
