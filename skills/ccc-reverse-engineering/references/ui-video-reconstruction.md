# 视频与界面逆向复刻实战指南 (Video-to-Code Reference)

本指南针对从演示视频、录屏或截图中 1:1 复刻 Web 网站或应用界面的完整工程化步骤。

---

## 一、关键帧分解标准

当接收到一段视频时，按以下维度拆分截取关键帧：

1. **宏观视图（Shell Layout）**
   - 顶部导航栏（Navbar）：Logo 尺寸、导航链接、搜索框形态、右侧用户头像与操作区。
   - 侧边栏（Sidebar）：展开宽度（通常 240~260px）、折叠宽度（64~72px）、图标与文字对齐方式、激活项（Active item）背景高亮与左侧指示条。
   - 主内容区（Main Stage）：页面最大宽度（Container max-w）、内外边距、背景对比色（如 `#F8FAFC` 与卡片 `#FFFFFF`）。

2. **状态视图（State Matrix）**
   - **默认态**：初次加载完成时的展示视图。
   - **空状态（Empty state）**：无数据时的插画与文字引导。
   - **加载中（Loading / Skeleton）**：骨架屏的色块分布。
   - **动态浮层（Overlay）**：
     - 下拉菜单（Dropdown）：弹出位置、阴影（通常为 `shadow-lg` 或 `shadow-xl`）、圆角。
     - 模态对话框（Modal Dialog）：遮罩层不透明度（`bg-black/50` 或 `backdrop-blur-sm`）、弹窗居中与关闭按钮。
     - 抽屉（Drawer / Sheet）：从右侧或底部滑出。

---

## 二、CSS 与设计 Token 快速反推

根据视频画面快速确定 Tailwind 配置与设计令牌：

### 1. 配色方案反推模板
```css
:root {
  /* 观察视频界面的主要基调 */
  --bg-app: #0f172a;           /* 深色主题背景 或 #f8fafc 浅色 */
  --bg-card: #1e293b;          /* 卡片与组件背景 */
  --border-subtle: #334155;    /* 分割线与边框 */
  
  /* 品牌与强调色 */
  --primary: #3b82f6;          /* 视频中高亮按钮与选中状态的色调 */
  --primary-hover: #2563eb;
  
  /* 文本灰阶 */
  --text-main: #f1f5f9;        /* 标题与主要文本 */
  --text-muted: #94a3b8;       /* 副标题、说明与次要标签 */
}
```

### 2. 字体与间距反推
* **字号梯度**：
  * 大数字指标（Hero KPI）：`text-3xl` (30px) ~ `text-4xl` (36px)，字重 `font-bold` 或 `font-semibold`。
  * 卡片标题：`text-base` (16px) 或 `text-lg` (18px)，字重 `font-medium`。
  * 列表与正文：`text-sm` (14px)。
  * 辅助说明、时间戳、Tag 标签：`text-xs` (12px)。
* **圆角层次**：
  * 按钮/输入框：`rounded-md` (6px) 或 `rounded-lg` (8px)。
  * 内容卡片：`rounded-xl` (12px) 或 `rounded-2xl` (16px)。
  * 标签与头像：`rounded-full`。

---

## 三、Mock 数据反推规范

不要在组件中硬编码零散数据，必须定义清晰的 Mock 数据模型：

```typescript
// 示例：从视频中看到的监控仪表盘数据模型
export interface MetricOverview {
  totalUsers: number;
  activeSessions: number;
  growthRate: number; // 如 "+12.5%"
  chartData: Array<{ time: string; value: number }>;
}

export interface ActivityItem {
  id: string;
  user: { name: string; avatar: string; email: string };
  action: string;
  target: string;
  timestamp: string;
  status: 'success' | 'warning' | 'failed';
}

// 导出的完整初始模拟数据集
export const mockDashboardData: {
  metrics: MetricOverview;
  recentActivities: ActivityItem[];
} = {
  // 根据视频中实际文字和数字填写...
};
```

---

## 四、自检与交付流程

1. **首轮视觉自查**：左右分屏对比生成的界面与原视频截图，确认关键图标、文字对齐无明显偏差。
2. **交互连通自查**：测试所有按钮、切换 Tab、下拉菜单，保证点击有明显的反馈（hover/active 效果）。
3. **打包验证**：确保无缺失静态资源，图表组件（如 Recharts / Chart.js）可平滑加载渲染。
