#!/system/bin/sh
# Wait for MITEE keymint to register before TWRP starts metadata decrypt.
i=0
while [ "$(getprop init.svc.vendor.keymint-mitee)" != "running" ] && [ "$i" -lt 50 ]; do
    sleep 0.1
    i=$((i + 1))
done
sleep 1
exit 0