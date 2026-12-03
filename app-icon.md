# 应用图标规范

本规范规定移动应用的启动图标与商店图标的素材、工程声明与验证，适用于产出 Android 应用包（APK、AAB）或 iOS 应用包的原生工程与 Flutter 工程。不包含：应用内界面图标、通知栏小图标与 Web 图标，这些由工程的设计规范或对应平台的规范约定；图标资源的命名见[命名规范](naming.md#6-app-资源与设备协议)。

本规范的用词按[规范编写规范](authoring.md#5-用词)理解。

## 1 素材

- 每个应用应维护一份图标源文件，放在工程约定的位置，作为启动图标与商店图标各尺寸产物的唯一来源。产物由工具从源文件生成，不手工修改。
- 源文件宜为矢量（SVG、PDF），或边长不小于 1024 px 的无损 PNG，以便各尺寸产物清晰。
- 源文件宜分层提供：不透明的背景层、透明底的前景层，以及单色层（见 2.3）。只有一张满版合成图时，按 2.2 处理。
- 各层不应预先绘制圆角、形状遮罩或外投影，原因是 Android、iOS 与商店都会按设备动态施加。
- 只供生成工具读取的源文件（如单色层源图）不应放在运行时资源目录（如 Flutter 的 `assets/`），以免打进应用包。

## 2 Android 启动图标

### 2.1 声明

- 应在 `res/mipmap-anydpi-v26/ic_launcher.xml` 中以 `<adaptive-icon>` 声明 `<background>`、`<foreground>` 与 `<monochrome>` 三层，`AndroidManifest.xml` 的 `android:icon` 指向 `@mipmap/ic_launcher`。原因是只提供位图时，Android 8.0 及以上的启动器会把图标缩小后放进白色底板，与其他应用不一致。
- `minSdk` 低于 26 时，还应提供 mdpi 至 xxxhdpi 的位图 `mipmap-*/ic_launcher.png`，供旧系统使用。
- 不必声明 `android:roundIcon`。声明时，它也应指向自适应图标，原因是圆形启动器优先使用它。

### 2.2 尺寸与构图

- 各层画布应为 108 × 108 dp。系统遮罩只显示中间 72 × 72 dp，外沿各 18 dp 留给遮罩形状与视差、缩放等动效。
- 品牌标志（logo）应位于中间直径 66 dp 的安全区内，且宽高不小于 48 dp。安全区在任何遮罩形状下都完整可见。
- 背景层应满版、不透明。纯色背景宜引用颜色资源。
- 前景层与单色层宜用 VectorDrawable。用位图时，xxxhdpi 的画布为 432 × 432 px，安全区直径为 264 px。
- 图标是一张满版插画（主体延伸到边缘）时，宜整图作前景层，四边各内缩画布的 16%，约 73 dp，略大于 72 dp 视口；背景层取插画边缘的颜色。这样各遮罩下的构图与商店图标一致；略大于视口，以免缩放取整时在边缘露出背景色。
- logo 位于纯色或渐变底上时，按 logo 在整图中的占比计算内缩，使 logo 落在 48–66 dp。例如 logo 宽度占整图 55% 时，内缩约 9%，logo 约 48 dp。

### 2.3 单色层

- 应提供 `<monochrome>` 层。Android 13 起，用户开启主题图标后，系统按壁纸配色给单色层着色；Android 16 QPR2 起，未提供单色层的应用由系统自动生成，效果不受应用控制。
- 单色层只取透明度，颜色由系统决定。它应是透明底上的单一剪影或线稿，主体与彩色图标一致，构图规则同 2.2。
- 单色层宜由设计提供；没有设计稿时，可从图标源文件派生，例如把主体的深色部分作为透明度。

### 2.4 Flutter 工程

- 用 `flutter_launcher_icons` 生成时，应同时配置 `adaptive_icon_background`、`adaptive_icon_foreground` 与 `adaptive_icon_monochrome`，并显式写出 `adaptive_icon_foreground_inset`。原因是只配置 `image_path` 时，该工具只生成位图，不生成自适应图标。
- 该工具对前景层与单色层使用同一个内缩值，所以单色层源图应与前景层源图同尺寸、同构图。
- 重新生成会覆盖位图与 iOS 图标。提交前应核对差异，源文件未变的产物保留原文件，以免提交没有实际变化的二进制文件。

## 3 iOS 应用图标

- 宜用 Icon Composer 制作分层的 `.icon` 文件，在其中设定背景、前景层位置，以及默认、深色与单色外观。Xcode 会为 iOS 26 之前的系统生成位图回退。
- 采用 `.icon` 时，应把它放在 App 目标的源码目录（Flutter 为 `ios/Runner/`）并加入 Xcode 工程；文件名（不含扩展名）应等于构建设置 `ASSETCATALOG_COMPILER_APPICON_NAME` 的值。
- 不用 `.icon` 时，应在 asset catalog 中提供 1024 × 1024 px 的单尺寸位图，色彩空间为 sRGB 或 Display P3。
- 默认外观的位图不应含 alpha 通道，即使全部像素不透明也不行，否则 App Store Connect 上传校验报 ITMS-90717。Flutter 工程用 `flutter_launcher_icons` 时，设 `remove_alpha_ios: true`。
- 宜提供深色与着色外观，未提供时由系统自动生成。深色外观的位图应保留透明底，由系统绘制深色背景。
- 各层应为不带圆角的正方形，主体居中，以免系统调整圆角时被截断。

## 4 商店图标

- Google Play 图标应为 512 × 512 px、32 位 PNG、sRGB、不超过 1024 KB 的满版正方形，不带圆角与投影。Play 会动态施加边长 30% 的圆角和投影。
- Google Play 图标不应透明，原因是透明处会显示 Play 界面的底色。
- 商店图标与启动图标应是同一设计：满版插画铺满整张；有独立形状的 logo 按 Play 的 keyline 网格放置。
- 图标中不应用文字或图形表示排名、促销、参与的 Play 计划或其他误导信息。
- App Store 图标取自应用包内的图标，不单独上传，其要求见第 3 章。

## 5 验证

- Android 声明：构建产物 `aapt2 dump badging` 输出的 `application:` 行中，`icon` 应指向 `mipmap-anydpi-v26` 下的 XML；声明了 `roundIcon` 的同样核对。
- release 包开启资源路径缩短后，图标路径会变短。此时用 `aapt2 dump xmltree --file <路径>` 核对根元素为 `adaptive-icon`，且含背景、前景与单色三层。
- 工程有构建门禁的，宜在门禁中自动核对上面两条。
- 构图：用 Android Studio 的图标预览或设计模板，查看圆形、圆角方形、方圆形遮罩下安全区内容完整，单色层着色后可辨认。
- Android 真机：在 Android 8.0 及以上的启动器上，图标显示为整块，没有白色底板；在 Android 13 及以上开启主题图标后，显示单色层。
- iOS：构建产物的 `Info.plist` 含 `CFBundleIcons`，`Assets.car` 含图标；以 App Store Connect 上传校验通过为证据。在主屏幕查看默认、深色与着色外观。
- 商店：上传前核对尺寸、格式与透明度，上架后在商店页查看渲染效果。

## 6 依据

以下资料于 2026-12-03 核对：

- Android Developers：[Adaptive icons](https://developer.android.com/develop/ui/views/launch/icon_design_adaptive)
- Android Developers：[Google Play icon design specifications](https://developer.android.com/distribute/google-play/resources/icon-design-specifications)
- Google Play 管理中心帮助：[元数据政策](https://support.google.com/googleplay/android-developer/answer/9898842)
- Apple Human Interface Guidelines：[App icons](https://developer.apple.com/design/human-interface-guidelines/app-icons)
- Apple Developer：[Configuring your app icon using an asset catalog](https://developer.apple.com/documentation/xcode/configuring-your-app-icon)、[Icon Composer](https://developer.apple.com/icon-composer/)
- Apple Developer Forums：[App Store 图标的 alpha 通道校验](https://developer.apple.com/forums/thread/86829)
- pub.dev：[flutter_launcher_icons](https://pub.dev/packages/flutter_launcher_icons)
