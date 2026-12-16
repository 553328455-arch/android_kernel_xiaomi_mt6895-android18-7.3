### AnyKernel3 Ramdisk Mod Script
## MT6895 / xaga (android18-7.3) kernel package
## 基于 osm0sis @ xda-developers 的模板，只保留最小可用部分

### AnyKernel setup
properties() { '
kernel.string=MT6895 7.3.0 xaga kernel
do.devicecheck=1
do.modules=0
do.systemless=0
do.cleanup=1
do.cleanuponabort=0
device.name1=xaga
device.name2=
device.name3=
device.name4=
device.name5=
supported.versions=
supported.patchlevels=
supported.vendorpatchlevels=
'; } # end properties


### AnyKernel install
BLOCK=/dev/block/bootdevice/by-name/boot;
IS_SLOT_DEVICE=auto;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

# import functions/variables and setup patching - see for reference (DO NOT REMOVE)
. tools/ak3-core.sh;

dump_boot;
write_boot;
## end boot install
