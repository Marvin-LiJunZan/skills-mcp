# 静态反编译与代码还原指南 (Decompilation & Symbol Recovery)

本指南针对从反编译器（Ghidra、IDA Pro、Binary Ninja）中导出的 C 伪代码进行语义还原与重构。

---

## 一、符号还原策略 (`rev-symbol`)

反编译器默认生成的变量名如 `a1`, `a2`, `v3`, `sub_140001020`，必须结合上下文进行推导：

### 1. 依据 API 与字符串交叉引用（XRefs）
* 如果 `sub_140001020` 内部包含了字符串 `"Authorization: Bearer %s"` 并且调用了 `socket_send`，则将其重命名为 `send_auth_request`。
* 如果变量作为 `malloc(size)` 的参数传入，将其命名为 `alloc_size` 或 `buffer_capacity`。

### 2. 依据循环变量与计数器
* 循环内的 `i`、`j` 常常被反编译器解析为 `v4`, `v5`。恢复为标准计数器或游标指针 `curr_byte_ptr`。

---

## 二、结构体与内存布局重建 (`rev-struct`)

反编译器常以基址 + 偏移的方式访问结构体成员：

### 原始代码表现
```c
int __fastcall sub_140002100(__int64 a1, const char *a2) {
    if (!a1 || !a2) return -1;
    *(DWORD *)(a1 + 4) = 1;                     // 状态置位
    *(DWORD *)(a1 + 8) = strlen(a2);             // 长度记录
    *(_QWORD *)(a1 + 16) = strdup(a2);           // 字符串指针
    return 0;
}
```

### 重构还原后的规范定义
```c
// 1. 定义清晰的结构体
typedef struct {
    uint32_t magic;          // 0x00: 标识符
    uint32_t state;          // 0x04: 运行状态 (1: ready)
    uint32_t str_len;        // 0x08: 字符串长度
    uint32_t padding;        // 0x0C: 内存对齐填充 (64位对齐)
    char*    str_data;       // 0x10: 复制的字符串指针
} SessionContext;

// 2. 还原后的重构函数
int32_t session_init(SessionContext* session, const char* raw_str) {
    if (session == NULL || raw_str == NULL) {
        return -1;
    }
    session->state = 1;
    session->str_len = (uint32_t)strlen(raw_str);
    session->str_data = strdup(raw_str);
    return 0;
}
```

---

## 三、控制流平坦化与混淆反混淆识别

1. **State Dispatcher 模式**：
   * 观察到巨大的 `switch (state)` 嵌套在 `while (1)` 中，且各个 `case` 内部修改 `state` 变量跳转到下一个 `case`。
   * **还原策略**：提取每个 `case` 的执行块，按照状态跳转关系绘制有向图，串联为线性的 `if-else` 或顺序执行语句。
2. **死代码与不透明谓词（Opaque Predicates）**：
   * 类似 `if ((x * x + x) % 2 == 0)`（数学上恒为真），直接剔除 `else` 分支并展开主要代码逻辑。
