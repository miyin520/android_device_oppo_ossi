# prebuilt/

第一阶段**不需要**这里的任何东西：boot / init_boot / vendor_boot / dtbo 全部沿用原厂。

要换自编内核时，把上一轮那两个仓库（MGK/Kleaf 构建）的 `out/dist` 产物放进来：

```
prebuilt/
├── Image                       <- out/dist/kernel_device_modules-6.6/*/Image
├── dtb/                        <- k6899v1_64.dtb 等（BOARD_PREBUILT_DTBIMAGE_DIR 要的是目录）
└── dtbo.img                    <- 若 MGK 没出 dtbo.img，用原厂 dtbo 先顶着
```

然后打开 `BoardConfig.mk` 里那三行注释。
**注意**：`vendor_dlkm` 里的 368 个 ko 是按 6.6.118 编的，换内核必须连 ko 一起换。
