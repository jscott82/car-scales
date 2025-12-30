# Car Scales

Reads corner weights from Proform USB scales (CH372/CH375 USB chip) for corner
balancing the race car, and a workbook to work out the balance.

## Files
- `usbGetWeights.py` - reads the four corner weights. Uses the 32-bit `CH375DLL.DLL`
  installed with the Proform software (`C:\Program Files (x86)\Proform`); run with 32-bit Python.
- `probeforbattery.py` - 64-bit version using `CH375DLL64.dll` from the CH372 driver
  package; prints FL/FR/RL/RR as they change.
- `CornerBalance.xlsm` - corner-balance calculator (Excel, with macros).

## Driver
The WCH CH372/CH375 driver package is a vendor download, so it is not in git.
A copy lives in OneDrive under `MyProjects/car-scales`. `probeforbattery.py`
expects the DLL at `C:\apps\CarScales\CH372DRV\DRIVER`; change `DLL_DIR` if it moves.
