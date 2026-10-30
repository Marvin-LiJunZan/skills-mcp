# Frida 动态追踪与插桩模版 (Frida Dynamic Tracing Reference)

本文件提供常用的 Frida 动态追踪与 Hook 模版，用于跨平台应用、动态抓包与函数审计。

---

## 一、Native C/C++ 函数 Hook 模板

用于拦截导出函数或指定内存地址的 Native 函数调用：

```javascript
// hook_native.js
function hookNativeFunction(targetAddress, funcName) {
    Interceptor.attach(targetAddress, {
        onEnter: function (args) {
            this.startTime = Date.now();
            console.log(`\n[+] ====== Calling ${funcName} ======`);
            console.log(`    Arg0 (Pointer/Int): ${args[0]}`);
            
            // 如果 Arg1 是字符串
            try {
                console.log(`    Arg1 (String): ${args[1].readCString()}`);
            } catch (e) {
                console.log(`    Arg1 (Raw): ${args[1]}`);
            }
            
            // 打印调用栈回溯
            console.log('    Call Stack:\n' +
                Thread.backtrace(this.context, Backtracer.ACCURATE)
                    .map(DebugSymbol.fromAddress).join('\n')
            );
        },
        onLeave: function (retval) {
            console.log(`[-] Exiting ${funcName}, Return: ${retval} (${Date.now() - this.startTime}ms)`);
        }
    });
}

// 示例：Hook 导出符号
var putsPtr = Module.findExportByName(null, "puts");
if (putsPtr) {
    hookNativeFunction(putsPtr, "puts");
}
```

---

## 二、内存 Buffer HexDump 打印模版

用于查看网络加密前后、压缩前后的原始 Buffer：

```javascript
function inspectBuffer(ptr, length) {
    if (!ptr.isNull() && length > 0) {
        var buf = ptr.readByteArray(length);
        console.log(hexdump(buf, {
            offset: 0,
            length: length,
            header: true,
            ansi: true
        }));
    }
}
```

---

## 三、网络请求与解密拦截最佳实践

1. **确定切入点**：
   * 优先在标准库网络收发函数（如 `send`, `recv`, `SSL_write`, `SSL_read`）上下断点。
2. **防崩溃处理**：
   * 读取指针时统一使用 `try { ... } catch (e) { ... }` 包裹，避免因为野指针或非法内存导致宿主进程崩溃。
3. **数据重放防篡改**：
   * 仅记录请求 Payload，如需替换返回值，务必检查长度字段（Length Header）是否需要同步更新。
