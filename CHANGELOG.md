<a id="v0.0.1"></a>
# [v0.0.1](https://github.com/OHF-Voice/linux-peripherals-controller/releases/tag/v0.0.1) - 2026-12-08

<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### Breaking Changes 🛠
* Add the ReSpeaker Lite and name the ReSpeaker USB Mic Array after its XVF3000 chip by [@florian-asche](https://github.com/florian-asche) in [#21](https://github.com/OHF-Voice/linux-peripherals-controller/pull/21)
### Exciting New Features 🎉
* Report a long press on buttons that repeat by [@florian-asche](https://github.com/florian-asche) in [#9](https://github.com/OHF-Voice/linux-peripherals-controller/pull/9)
* Follow the review of the LVA peripheral API version 2 by [@florian-asche](https://github.com/florian-asche) in [#15](https://github.com/OHF-Voice/linux-peripherals-controller/pull/15)
* Show a ringing timer while LVA has no Home Assistant connection and accept paused timers by [@florian-asche](https://github.com/florian-asche) in [#17](https://github.com/OHF-Voice/linux-peripherals-controller/pull/17)
* Keep the device configuration and the data in named Docker volumes by [@florian-asche](https://github.com/florian-asche) in [#20](https://github.com/OHF-Voice/linux-peripherals-controller/pull/20)
* Give entities readable names in Home Assistant by [@florian-asche](https://github.com/florian-asche) in [#23](https://github.com/OHF-Voice/linux-peripherals-controller/pull/23)
* Show LPC as "LPC - Linux Peripheral Controller" in Home Assistant by [@florian-asche](https://github.com/florian-asche) in [#26](https://github.com/OHF-Voice/linux-peripherals-controller/pull/26)
* Show LPC as "LPC - <MAC>" in Home Assistant by [@florian-asche](https://github.com/florian-asche) in [#27](https://github.com/OHF-Voice/linux-peripherals-controller/pull/27)
* Show the Jabra Speak 410 states with the LED bits tried on the device by [@florian-asche](https://github.com/florian-asche) in [#29](https://github.com/OHF-Voice/linux-peripherals-controller/pull/29)
* Show a lost connection to LVA and to Home Assistant in purple by [@florian-asche](https://github.com/florian-asche) in [#40](https://github.com/OHF-Voice/linux-peripherals-controller/pull/40)
### Other Changes
* Follow the feedback on the LVA peripheral API version 2 by [@florian-asche](https://github.com/florian-asche) in [#2](https://github.com/OHF-Voice/linux-peripherals-controller/pull/2)
* Connect to the LVA peripheral API version 2 and choose the display function by [@florian-asche](https://github.com/florian-asche) in [#3](https://github.com/OHF-Voice/linux-peripherals-controller/pull/3)
* Detect single, double, triple and long presses of a button by [@florian-asche](https://github.com/florian-asche) in [#4](https://github.com/OHF-Voice/linux-peripherals-controller/pull/4)
* Decide what a press of a button does by its role by [@florian-asche](https://github.com/florian-asche) in [#5](https://github.com/OHF-Voice/linux-peripherals-controller/pull/5)
* Add a logo and a banner to the README by [@florian-asche](https://github.com/florian-asche) in [#11](https://github.com/OHF-Voice/linux-peripherals-controller/pull/11)
* Name the project Linux Peripheral Controller in the banner and the preview by [@florian-asche](https://github.com/florian-asche) in [#12](https://github.com/OHF-Voice/linux-peripherals-controller/pull/12)
* Describe device types and the colors and patterns of the display functions by [@florian-asche](https://github.com/florian-asche) in [#6](https://github.com/OHF-Voice/linux-peripherals-controller/pull/6)
* Read and check the device configuration file by [@florian-asche](https://github.com/florian-asche) in [#7](https://github.com/OHF-Voice/linux-peripherals-controller/pull/7)
* Put a device together from device type and device configuration by [@florian-asche](https://github.com/florian-asche) in [#8](https://github.com/OHF-Voice/linux-peripherals-controller/pull/8)
* Tell LVA about the hardware mute of the device and pass on its requests by [@florian-asche](https://github.com/florian-asche) in [#10](https://github.com/OHF-Voice/linux-peripherals-controller/pull/10)
* Bump websockets from 12 to 17.4 by [@dependabot](https://github.com/dependabot)[bot] in [#1](https://github.com/OHF-Voice/linux-peripherals-controller/pull/1)
* Cancel superseded image builds and forbid direct pushes to main by [@florian-asche](https://github.com/florian-asche) in [#13](https://github.com/OHF-Voice/linux-peripherals-controller/pull/13)
* Add end-to-end tests with a real LPC process and a fake LVA by [@florian-asche](https://github.com/florian-asche) in [#16](https://github.com/OHF-Voice/linux-peripherals-controller/pull/16)
* Run the devices with drivers, a file per device type and the ESPHome API for Home Assistant by [@florian-asche](https://github.com/florian-asche) in [#19](https://github.com/OHF-Voice/linux-peripherals-controller/pull/19)
* Add VS Code tasks for local checks and the Docker dev setup by [@florian-asche](https://github.com/florian-asche) in [#22](https://github.com/OHF-Voice/linux-peripherals-controller/pull/22)
* Give every device type its own complete definition by [@florian-asche](https://github.com/florian-asche) in [#25](https://github.com/OHF-Voice/linux-peripherals-controller/pull/25)
* Add a hardware note for the ReSpeaker lite by [@florian-asche](https://github.com/florian-asche) in [#24](https://github.com/OHF-Voice/linux-peripherals-controller/pull/24)
* Let every checkout run its own Compose project by [@florian-asche](https://github.com/florian-asche) in [#28](https://github.com/OHF-Voice/linux-peripherals-controller/pull/28)
* Take the MAC address of the network interface, as LVA does by [@florian-asche](https://github.com/florian-asche) in [#31](https://github.com/OHF-Voice/linux-peripherals-controller/pull/31)
* Bump actions/upload-artifact from 4 to 7 by [@dependabot](https://github.com/dependabot)[bot] in [#35](https://github.com/OHF-Voice/linux-peripherals-controller/pull/35)
* Run the PR workflows without pull_request_target by [@florian-asche](https://github.com/florian-asche) in [#37](https://github.com/OHF-Voice/linux-peripherals-controller/pull/37)
* Fix the changelog workflow failing on root-owned git files by [@florian-asche](https://github.com/florian-asche) in [#38](https://github.com/OHF-Voice/linux-peripherals-controller/pull/38)

## New Contributors
* [@florian-asche](https://github.com/florian-asche) made their first contribution in [#2](https://github.com/OHF-Voice/linux-peripherals-controller/pull/2)
* [@dependabot](https://github.com/dependabot)[bot] made their first contribution in [#1](https://github.com/OHF-Voice/linux-peripherals-controller/pull/1)

**Full Changelog**: https://github.com/OHF-Voice/linux-peripherals-controller/commits/v0.0.1

[Changes][v0.0.1]


[v0.0.1]: https://github.com/OHF-Voice/linux-peripherals-controller/tree/v0.0.1

<!-- Generated by https://github.com/rhysd/changelog-from-release v3.9.1 -->
