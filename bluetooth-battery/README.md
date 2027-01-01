# Bluetooth Battery

See the reported battery level of each connected Bluetooth device directly in your Noctalia bar. Each device has its own icon, a circular level indicator and a subtle inner fill.

![Illustrated preview of device indicators](thumbnail.webp)

## Plugin

| Field | Value |
| --- | --- |
| ID | `eart123/bluetooth-battery` |
| Bar widget | `battery` |
| Panel | `details` |

## Requirements

- `python3` with the standard library.
- `bluetoothctl` from BlueZ, with a working Bluetooth adapter and service.
- Noctalia with plugin API 51 or newer.

## Usage

Enable the plugin and add `eart123/bluetooth-battery:battery` to your bar in Noctalia's bar widget settings. Connect a Bluetooth device that reports its battery to BlueZ.

The bar displays one icon per device. The ring and inner fill follow the reported percentage. Indicators turn red at 20% or below. Hover for device names and percentages, or click to open the details panel. The widget hides when no connected device reports a battery.

Open the panel with

```sh
noctalia msg panel-toggle eart123/bluetooth-battery:details
```

## Notes

The helper reads connected devices using `bluetoothctl devices Connected` and `bluetoothctl info` every 30 seconds. Devices without a BlueZ battery percentage are omitted. Device type comes from the BlueZ icon name, with a name-based fallback for common peripherals. Unknown devices use a Bluetooth icon.

The helper writes generated SVG icons to the plugin data directory. It does not pair devices or contact network services. Preview levels are illustrative.

## License

MIT.
