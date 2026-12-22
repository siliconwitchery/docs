---
title: S2 Module datasheet
description: Hardware datasheet for the LTE-enabled S2 Module
image: /assets/images/s2-module-annotated-masthead.png
nav_order: 1
parent: "S2 & Superstack"
---

# S2 Module
{: .no_toc }
{: .d-inline-block }
Active
{: .label .label-blue }

---

![Silicon Witchery S2 Module](/assets/images/s2-module-annotated-masthead.png)

The S2 is a cellular IoT module built around the Nordic nRF9151, an ARM system in package with LTE Cat-M1 and GNSS. It has SPI, I<sup>2</sup>C, analog and digital IO, and power management with battery charging. Every S2 has a SoftSIM and a data plan built in. It runs Lua code that you upload over cellular with Superstack, so you need no debugger or local toolchain.

[Add Superstack to your AI app](/pages/s2-superstack#step-1-add-superstack-to-your-ai-app){: .btn .btn-purple}
[Get started](/pages/s2-superstack){: .btn .btn-purple}
[Lua reference](/pages/superstack/lua){: .btn}
[Examples](/pages/superstack/examples){: .btn}

## Feature summary
{: .no_toc}

### Hardware
{: .no_toc}
- ARM SiP with integrated LTE Cat-M1 and GNSS
- Built-in antenna supporting major LTE bands
- Multiple I/O: SPI, I<sup>2</sup>C, analog inputs, GPIO
- Advanced power management with battery charging
- Multiple power inputs with low power modes

### Connectivity
{: .no_toc}
- SoftSIM built in, with LTE-M in the [countries listed below](#lte--gnss-connectivity)
- Data plan included, with no contract
- Pairs with a fleet by its IMEI and a press of its pairing button
- Variant with external antenna connectors

### Development
{: .no_toc}
- Runs Lua code uploaded over cellular
- Sends its log over cellular
- Installs firmware updates automatically
- No debugger or local toolchain needed

## Use cases
{: .no_toc}

### Industrial & Manufacturing
{: .no_toc}
- Remote equipment monitoring and predictive maintenance
- Environmental monitoring in factories
- Production line automation and monitoring

### Smart Agriculture
{: .no_toc}
- Crop monitoring and automated irrigation
- Livestock tracking and health monitoring
- Weather station networks

### Smart Cities & Infrastructure
{: .no_toc}
- Energy consumption optimization
- Environmental sensing networks
- Waste management optimization
- Occupancy monitoring
- Traffic flow monitoring

### Supply Chain & Logistics
{: .no_toc}
- Cold chain monitoring
- Asset tracking and management
- Warehouse automation
- Fleet tracking and diagnostics

---

## Contents
{: .no_toc}

1. TOC
{:toc}

---

## Block diagram

The S2 Module features two key devices:

- ARM Cortex-M33 System in Package with Cellular & GNSS - [Nordic nRF9151](https://docs.nordicsemi.com/bundle/ps_nrf9151/page/nRF9151_html5_keyfeatures.html)
- Power management IC with switching regulation & battery charging - [Nordic nPM1300](https://docs.nordicsemi.com/bundle/ps_npm1300/page/keyfeatures_html5.html)

The module includes all supporting circuitry such that no external hardware except a simple power source is needed to operate the device.

{% include diagrams/s2-module-block-diagram.svg title="S2 Module block diagram: inside the S2 Module, the nRF9151 cellular SoC drives the LTE antenna, which links to the cellular network, and the GNSS antenna, which links to satellites. The pairing button feeds the nRF9151, and the nRF9151 drives the status LEDs. The nRF9151 exchanges data with the 6x IO ports, which offer GPIO, I2C, SPI and analog to external devices, and with the nPM1300 PMIC. The PMIC takes power from the USB power port, exchanges power with the external power port and the battery port, and supplies VIO1 and VIO2 to the IO ports." %}

The device exposes a range of I/O that can be used to connect external devices and features smart power management to run off either external power or a single-cell lithium polymer battery, saving power whenever possible.

A single button is included for easy setup and two status LEDs indicate network and power status at a glance.

The integrated antenna covers the LTE and GPS bands listed in [LTE & GNSS connectivity](#lte--gnss-connectivity). A variant with [external antenna connectors](#external-antenna-variant) is available for designs where the built-in antenna is not suitable.

## Pinout

The S2 Module features six IO ports and three power ports. Digital IO is freely configurable across all ports, while analog inputs are limited to certain pins. A detailed description of all the pins is shown in the diagram below.

{% include diagrams/s2-module-top-pinout.svg title="S2 Module top pinout. IO ports A, B and C are on the left edge, top to bottom, and IO ports F, E and D on the right edge, top to bottom. Ports A and B: pin 1 GND, pin 2 VOUT1, pin 3 A0 or B0, pin 4 A1 or B1. Port C: pin 1 GND, pin 2 VOUT1, pins 3 to 7 C0 to C4. Ports E and F: pin 1 GND, pin 2 VOUT2, pin 3 E0 or F0, pin 4 E1 or F1. Port D: pin 1 GND, pin 2 VOUT2, pins 3 to 7 D0 to D4. C2 to C4 and D0 to D4 support analog input. The power port on the bottom left has pin 1 VSYS, pin 2 VIN and pin 3 GND. The battery port on the bottom right has pin 1 VBATT and pin 2 GND." %}

The bottom of the module additionally exposes the same IO as the physical connectors such that the board can be mounted to a carrier PCB and electrically interfaced via pogo-pins. See the section on [mechanical dimensions](#mechanical-dimensions) for a recommended landing pattern.

{% include diagrams/s2-module-bottom-pinout.svg title="S2 Module bottom pinout: pogo pin pads that carry the same signals as the top connectors, mirrored. IO ports F, E and D are on the left edge, top to bottom, and IO ports A, B and C on the right edge, top to bottom. Ports A and B: pin 1 GND, pin 2 VOUT1, pin 3 A0 or B0, pin 4 A1 or B1. Port C: pin 1 GND, pin 2 VOUT1, pins 3 to 7 C0 to C4. Ports E and F: pin 1 GND, pin 2 VOUT2, pin 3 E0 or F0, pin 4 E1 or F1. Port D: pin 1 GND, pin 2 VOUT2, pins 3 to 7 D0 to D4. C2 to C4 and D0 to D4 support analog input. The battery port pads on the bottom left are pin 1 VBATT and pin 2 GND. The power port pads on the bottom right are pin 1 VSYS, pin 2 VIN and pin 3 GND." %}

The table below summarizes all ports and pins. Pin 1 of every IO port is GND, and pin 2 is the port's power rail. The pin names shown are the exact strings used in [Lua code](/pages/superstack/lua).

| Port | Connector | Power rail | IO pins (connector pin №) | Analog capable |
|------|-----------|------------|---------------------------|----------------|
| PORTA | 4-pin | V<sub>OUT1</sub> | A0 (3), A1 (4) | - |
| PORTB | 4-pin | V<sub>OUT1</sub> | B0 (3), B1 (4) | - |
| PORTC | 7-pin | V<sub>OUT1</sub> | C0 (3), C1 (4), C2 (5), C3 (6), C4 (7) | C2, C3, C4 |
| PORTD | 7-pin | V<sub>OUT2</sub> | D0 (3), D1 (4), D2 (5), D3 (6), D4 (7) | D0, D1, D2, D3, D4 |
| PORTE | 4-pin | V<sub>OUT2</sub> | E0 (3), E1 (4) | - |
| PORTF | 4-pin | V<sub>OUT2</sub> | F0 (3), F1 (4) | - |

| Power connector | Pins |
|-----------------|------|
| Power Port | 1: V<sub>SYS</sub>, 2: V<sub>IN</sub>, 3: GND |
| Battery Port | 1: V<sub>BATT</sub>, 2: GND |

The 4-pin ports follow the [Stemma QT](https://learn.adafruit.com/introducing-adafruit-stemma-qt/what-is-stemma)/[Qwiic](https://www.sparkfun.com/qwiic) pin order, where pin 3 carries SDA and pin 4 carries SCL when used for I2C.

## Status LEDs & button

The button is the pairing button. It does nothing except pair the module with a fleet, so someone with access to the module in the field can't change what it does. To move the module to another fleet, unpair it with the [Superstack CLI](/pages/superstack/cli), then pair it again and press the button.

The status LEDs, meanwhile, indicate the networking and power status of the device throughout the lifetime of the application. 

{% include diagrams/s2-module-button-and-leds.svg title="S2 Module status LEDs and button: the power status LED sits left of the pairing button, and the network status LED sits right of it. All three are above the USB-C port." %}

The table below describes each of the LED states.

Both LEDs on means the module is starting or applying a firmware update. This lasts a moment.

While the code has [low power mode](/pages/superstack/lua#set-low-power-mode) or GPS on, the LEDs save power:

- After the module starts, both LEDs work as below until its first check-in with Superstack, or for 5 minutes if it can't check in.
- The power LED then stays off, even while a battery charges.
- The network LED then stays off while the module searches for a network. It still shows data transmission and firmware updates.

| Power LED | Meaning |
|-----------|---------|
| Short blinks  <br> ▁▇▁▁▁▁▁▁▁▁▇▁▁▁ | Running on battery power – No external power detected
| Slow blinking <br> ▇▇▇▇▁▁▁▁▇▇▇▇▁▁ | Battery charging
| Solid         <br> ▇▇▇▇▇▇▇▇▇▇▇▇▇▇ | Battery charged
| Short blanks  <br> ▇▇▇▁▇▇▇▇▇▇▇▇▁▇ | Running on external power – Battery absent or not charging

| Network LED | Meaning |
|-------------|---------|
| Slow blinking <br> ▇▇▇▇▁▁▁▁▇▇▇▇▁▁ | Searching for LTE network
| Solid         <br> ▇▇▇▇▇▇▇▇▇▇▇▇▇▇ | Connected to the network – Not paired with a fleet
| Fast blinking <br> ▇▇▁▁▇▇▁▁▇▇▁▁▇▇ | Pairing button pressed – Pairing with a fleet
| Off           <br> ▁▁▁▁▁▁▁▁▁▁▁▁▁▁ | Paired & idle
| Short blinks  <br> ▁▇▁▁▁▁▁▁▁▁▇▁▁▁ | Data transmission
| Strobe        <br> ▁▇▁▇▁▇▁▇▁▇▁▇▁▇ | Firmware updating **Do not power off**

### Automatic firmware updates

Silicon Witchery releases firmware updates for the S2 Module. The module installs them automatically, with no action from you.

An update takes several minutes:

1. The network status LED strobes while the module downloads the update. The code keeps running.
1. The module restarts to install it.
1. The module reconnects, and the code starts again from the beginning.

The module updates its modem firmware one version at a time, then its own firmware, so a module that is several versions behind repeats these steps. **Keep the module powered** until the network status LED blinks slowly while the module reconnects, and then turns off, or stays on for an unpaired module. Removing power during a download makes the download start again.

A module checks in with Superstack as soon as it reaches the network, within seconds whenever Superstack asks it to, such as after an upload, and every 15 minutes when nothing else prompts it. A new version of the module's own firmware that can't check in for 50 minutes is removed, and the module returns to the version it had before.

## LTE & GNSS connectivity

The S2 Module ships with **LTE Cat-M1** enabled with support for the following bands:
**1**, **2**, **3**, **4**, **5**, **8**, **18**, **19**, **20**, **25**, **26**, **65**, and **66**. All of which are supported by the integrated antenna. Additionally, the [external antenna variant](#external-antenna-variant) of the module supports the following bands: **12**, **13**, **17**, **28**, and **85**.

Each module has a SoftSIM and a data plan built in. Data is paid for with the [credit](/pages/superstack/credit) on the module's fleet.

The following countries are included in the data plan, with more added regularly. The list follows Onomondo's network list of 13 October 2026.

| Country | Connected | Country | Connected soon |
|---------|:---------:|---------|:--------------:|
| Austria        | ✅ | Argentina          | Validated 📶
| Belgium        | ✅ | Australia          | Validated 📶
| Colombia       | ✅ | Canada             | Validated 📶
| Costa Rica     | ✅ | Chile              | Validated
| Denmark        | ✅ | Croatia            | Validated
| Finland        | ✅ | Czechia            | Validated
| France         | ✅ | Dominican Republic | Validated
| Germany        | ✅ | Ecuador            | Validated
| Iceland        | 📶 | Estonia            | Validated
| Japan          | ✅ | Faroe Islands      | Validated
| Latvia         | ✅ | Greece             | Validated
| Liechtenstein  | ✅ | Hungary            | Validated
| Luxembourg     | ✅ | Ireland            | Validated
| Malta          | ✅ | Jamaica            | Validated
| Mexico         | ✅ | Lithuania          | Validated
| Netherlands    | ✅ | Portugal           | Validated
| New Zealand    | 📶 | Puerto Rico        | Validated
| Norway         | ✅ | Saudi Arabia       | Validated
| Poland         | ✅ | South Korea        | Validated
| Romania        | ✅ | Thailand           | Validated
| Singapore      | ✅ |                    |
| Slovakia       | ✅ |                    |
| Slovenia       | ✅ |                    |
| Spain          | ✅ |                    |
| Sweden         | ✅ |                    |
| Switzerland    | ✅ |                    |
| Taiwan         | ✅ |                    |
| Turkey         | ✅ |                    |
| United Kingdom | ✅ |                    |
| United States  | 📶 |                    |
| Uruguay        | 📶 |                    |

{: .note }
📶 - Buy the external antenna variant for this country. Its networks carry LTE-M on the 700 MHz bands 12, 13, 17 or 28, which the integrated antenna doesn't cover. In the United States and New Zealand the cities also have LTE-M on higher bands, so the integrated antenna works there but not in the countryside.

A country joins this table once all of it has LTE-M coverage. Many more countries, such as Italy, already have LTE-M in cities but not everywhere, so test one module at the site before you deploy a fleet there. Brazil and Israel have LTE-M networks, but their data costs many times more, so the S2 doesn't support them. If your country isn't listed, email [info@siliconwitchery.com](mailto:info@siliconwitchery.com) before you deploy.

The module also supports **GPS L1 C/A** and **QZSS L1 C/A** reception with a maximum accuracy of 2.0m in continuous tracking mode, or 3.4m in periodic tracking mode.

{% include diagrams/s2-module-lte-and-gnss.svg title="S2 Module LTE and GNSS section: the multi-band antenna runs along the top edge of the board. The GNSS matching circuits and the GNSS LNA and filter sit on the left, beside the gps marking. The LTE matching circuits sit on the right, beside the lte marking. The SiP with pre-programmed SIM sits in the centre." %}

### Antenna considerations

The S2 Module features an integrated multi-band antenna supporting all the LTE and GPS bands mentioned above. To ensure optimal performance of the antennas, the antenna area must be kept clear of metal objects, and the module must not be placed inside an enclosed metal area.

For optimum GPS accuracy, the antenna should have line of sight to open sky.

{% include diagrams/s2-module-antenna-clearance.svg title="S2 Module antenna clearance: keep a keep-out area clear of metal around the antenna. It extends 30mm above the top edge of the board, 30mm beyond each side of the board, and 12.2mm down from the top edge of the board." %}

### External antenna variant

If the mounting requirements for the module within an installation make it difficult for the integrated antenna to receive good reception, then a variant of the module is available with external antenna connectors. This variant allows the module to be placed inside metal enclosures with antenna routed outside to achieve better reception.

{% include diagrams/s2-module-external-antenna.svg title="S2 Module external antenna variant: the external GPS antenna connector sits beside the gps marking on the left of the board, and the external LTE antenna connector sits beside the lte marking on the right." %}

A wide variety of external antennas are available from various manufacturers. LTE antennas should support 698-960MHz and 1745-2200MHz with a VSWR of 3 or better. GPS antennas should support 1575MHz with a VSWR of 2 or better.

To keep within EU radio frequency exposure limits, an LTE antenna must have a gain of no more than 7 dBi from 698 to 960MHz and 11 dBi from 1710 to 2200MHz, and be installed at least 20cm from people.

Examples of external antennas are listed below:

- LTE: Pulse BTPA0061204G0C4A, with a [100mm](https://www.digikey.com/en/products/detail/pulse-electronics/BTPA0061204G0C4A04/23615135), [200mm](https://www.digikey.com/en/products/detail/pulse-electronics/BTPA0061204G0C4A03/23616867) or [312mm](https://www.digikey.com/en/products/detail/pulse-electronics/BTPA0061204G0C4A02/23613286) cable
- GPS: [Pulse ANTX100P001B15163](https://www.digikey.com/en/products/detail/pulse-electronics/ANTX100P001B15163/29447684)

## Power & battery interface

The S2 Module features an extensive power management solution built in. It can be powered in a variety of ways, includes lithium battery charging capabilities, as well as outputting multiple voltages to power sensors or other low power electronics. Additionally, the power management ensures low power operation of the module, saving power whenever possible.

{% include diagrams/s2-module-power-interfaces.svg title="S2 Module power interfaces: adjustable rail 0 powers the three IO ports on the left edge, and adjustable rail 1 powers the three IO ports on the right edge. The external power port, the USB-C power port and the battery port sit along the bottom edge, from left to right." %}

### Power inputs

The S2 Module features three options for input power:

- Standard 5V USB-C input – **V<sub>USB</sub>**
- External 5 - 17VDC input – **V<sub>IN</sub>**
- Single lithium polymer cell – **V<sub>BATT</sub>**

{% include diagrams/s2-module-power-inputs.svg title="S2 Module power inputs: the external power port takes VIN on pin 2 and GND on pin 3. Its pin 1 is the VSYS output, not an input. The battery port takes VBATT and GND, and a battery temperature sensor sits beside the battery port." %}

The USB-C input takes 5V, and the module draws up to 1.5A from it.

The external power port allows powering of the module from a DC voltage between 5 and 17V. Up to 1A may be drawn.

Finally, power can also be provided via a single lithium polymer cell. Further details on cell specifications are shown in the [battery charging](#battery-charger) section below, as well as the [electrical characteristic tables](#characteristics).

### Power outputs

The module has two voltage outputs which can be used for powering external sensors or components. **V<sub>OUT1</sub>** and **V<sub>OUT2</sub>** are adjustable, while **V<sub>SYS</sub>** is fixed.

| Rail | Exposed on | Max current draw | Adjustable voltage output |
|------|------------|-------------------------------------|--------------------------|
| **V<sub>OUT1</sub>** | PORTA, PORTB, PORTC | 100mA across all ports | Off or 1.8 - 3.3V *
| **V<sub>OUT2</sub>** | PORTD, PORTE, PORTF | 100mA across all ports | Off or 1.8 - 3.3V *
| **V<sub>SYS</sub>**  | External Power Port | 1A ⁑ | 5V

<p>* – **V<sub>OUT1</sub>** and **V<sub>OUT2</sub>** come from the same internal source, so they always have the same voltage. [`device.power.set_vout()`](/pages/superstack/lua#set-the-io-voltage-for-all-ports) sets both, and `0` turns both off.</p>

⁑ – **V<sub>SYS</sub>** is a 5V regulated output which powers everything on the module including **V<sub>OUT1</sub>**, **V<sub>OUT2</sub>**, the radio and battery charging. Its current capability is therefore highly dependent on what else is being powered. Assuming a suitable power input to one of the input ports, **V<sub>SYS</sub>** is capable of providing up to 1A of current.

{% include diagrams/s2-module-power-outputs.svg title="S2 Module power outputs: ports A, B and C on the left edge carry VOUT1 on pin 2, and ports D, E and F on the right edge carry VOUT2 on pin 2. Pin 1 of every IO port is GND, and the remaining pins are IO, not power. The external power port outputs VSYS on pin 1 and has GND on pin 3. Its pin 2 is the VIN input, not an output." %}

### Battery charger

The module features charging from a single lithium cell at a configurable current from 32mA to 800mA. The charge termination voltage can be set to 3.50, 3.55, 3.60 or 3.65V, or from 4.00 to 4.45V in 50mV steps. At boot, the charger uses 3.50V and 32mA until the code sets it with [`device.power.battery.set_charger_cv_cc()`](/pages/superstack/lua#configure-the-battery-charger). Higher capacity cells may be used, but will result in slower charge times.

On battery, the module draws at most 200mA from the cell while the charge current is 150mA or less, which includes the boot default. Above 150mA, it can draw up to 1A. Set a charge current above 150mA if the sensors and radio together need more than 200mA on battery.

The module features thermal regulation such that if the ambient temperature is too high to safely charge the battery, the PMIC will throttle the charge current to prevent damaging the cell. To ensure this feature works as expected, the cell must be placed against the module, and the designer should ensure to minimize any temperature differential between the cell and the module.


## Programming

The S2 Module comes programmed with the Superstack firmware and a SoftSIM with a data plan. You don't program it directly. Instead, you upload Lua code to it over cellular with Superstack, as the [getting started guide](/pages/s2-superstack) shows.

You can erase the module and load your own firmware. This also erases the SoftSIM and the module's Superstack identity, so the module can no longer use the data plan or Superstack.

{% include diagrams/s2-module-programming-port.svg title="S2 Module ARM SWD programming port: a six-pad Tag-Connect footprint on the back of the board, beside port D." %}

The S2 Module is compatible with [Tag-Connect TC2030-CTX](https://www.tag-connect.com/product/tc2030-ctx-6-pin-cable-for-arm-cortex) programming cables, which can be used in conjunction with [Segger J-Link debug probes](https://www.segger.com/debug-trace-embedded-systems/) for firmware development and debugging.

## Schematic

The full schematic of the S2 Module is shown in the diagram below.

[![Silicon Witchery S2 Module Schematics](/assets/images/s2-module-schematic.png)](/assets/files/s2-module-schematic.pdf)

---

## Characteristics

Ratings and characteristics of the module are listed below. For further details, the datasheets of the internal components may be referenced according to the schematic.

### Absolute maximum ratings

| Description | Min | Max |
|-------------|:---:|:---:| 
| USB input voltage: **V<sub>USB</sub>**                                                | -0.3V | 22V
| External input voltage: **V<sub>IN</sub>**                                            | -0.3V | 19V
| Battery input voltage: **V<sub>BATT</sub>**                                           | -0.3V | 5.5V 
| Output rail voltages: **V<sub>SYS</sub>**, **V<sub>OUT1</sub>**, **V<sub>OUT2</sub>** | -0.3V | 5.5V
| **PORTA** - **PORTF** IO voltages:                                                    | -0.3V | **V<sub>OUTx</sub>** + 0.3V
| LTE port RF input level*                                                              | -     | 10dBm
| LTE port maximum mismatch from 50Ω*                                                   | -     | VSWR of 10:1
| GPS port RF input level*                                                              | -     | 10dBm
| Storage temperature                                                                   | -40°C | 95°C

* – External antenna variant only

### Recommended operating conditions

| Description | Min | Max |
|-------------|:---:|:---:| 
| USB input voltage: **V<sub>USB</sub>**      | 4V    | 5.5V
| External input voltage: **V<sub>IN</sub>**  | 5V    | 17V
| Battery input voltage: **V<sub>BATT</sub>** | 2.3V  | 4.45V 
| Operating temperature                       | -40°C | 85°C

### Electrical characteristics

| Description | Min | Typ | Max |
|-------------|:---:|:---:|:---:| 
| USB overvoltage protection threshold                                | -          | 5.5V       | -
| USB power-on reset release voltage                                  | -          | 3.9V       | -
| USB brown-out trigger voltage with **V<sub>BATT</sub>** not present | -          | 3.8V       | -
| USB brown-out trigger voltage with **V<sub>BATT</sub>** present     | -          | 3.6V       | -
| USB input current draw: **I<sub>USB</sub>**                         | 1.8mA      | -          | 1.5A
| Resistance between **V<sub>USB</sub>** and **V<sub>SYS</sub>**      | -          | 300mΩ      | -
| External input current draw: **I<sub>IN</sub>**                     | 1mA        | -          | 1A
| Battery power-on reset release voltage                              | -          | 2.75V      | -
| Battery brown-out trigger voltage                                   | -          | 2.4V       | -
| Minimum **V<sub>BATT</sub>** voltage for charging                   | -          | 2.1V       | -
| Range of battery charging termination voltage                       | 3.50V<br>4.00V | 50mV steps | 3.65V<br>4.45V
| Range of battery charging constant current                          | 32mA       | 2mA steps  | 800mA
| Range of battery discharge current limit                            | 200mA      | -          | 1A
| Resistance between **V<sub>BATT</sub>** and **V<sub>SYS</sub>**     | -          | 160mΩ      | -
| Battery charger temperature accuracy                                | -          | 2°C        | -
| Trickle charge timeout                                              | -          | 10min      | -
| Charging timeout in CC or CV mode                                   | -          | 7h         | -

### RF characteristics

| Description | Min | Typ | Max |
|-------------|:---:|:---:|:---:|
| Supported LTE standard       | -       | LTE Rel-14 Cat-M1 HD-FDD                                                  | -
| Supported LTE bands          | -       | B1, B2, B3, B4, B5, B8, B12, B13, B17, B18, B19, B20, B25, B26, B28, B65, B66, B85 | -
| LTE transmission bandwidth   | -       | 1.4MHz                                                                    | -
| LTE RX frequency range       | 728MHz  | -                                                                         | 2200MHz
| LTE RX sensitivity low band  | -103dBm | -108dBm                                                                   | -
| LTE RX sensitivity high band | -103dBm | -107dBm                                                                   | -
| LTE TX frequency range       | 698MHz  | -                                                                         | 1980MHz
| LTE TX power output          | -40dBm  | -                                                                         | Power class 3: 23dBm<br>Power class 5: 20dBm
| LTE port impedance⁑          | -       | 50Ω                                                                       | -
| GPS sensitivity, cold start† | -       | -146.5dBm                                                                 | -
| GPS sensitivity, hot start†  | -       | -152.5dBm                                                                 | -
| GPS sensitivity, tracking†   | -       | -156.5dBm                                                                 | -
| GPS time to first fix        | 1.3s    | -                                                                         | 30.5s
| GPS accuracy                 | 1.8m    | -                                                                         | 3.1m
| GPS port impedance⁑          | -       | 50Ω                                                                       | -

⁑ – External antenna variant only

† – Nordic's figures for the nRF9151 with an external LNA and SAW filter, in open sky at 25°C. The S2 Module has both, in U3 on the [schematic](#schematic). These figures aren't measured on the S2 Module.

## Housing & mounting

Both variants of the module ships with a plastic housing, as well as a set of nylon screws and standoffs for easy mounting.

- 1x plastic housing
- 4x 12mm M2.5 countersunk screws
- 4x 6mm M2.5 hex standoffs
- 4x 4mm M2.5 pan head screws

The module may be mounted to either a chassis, or a host PCB. If using the internal antenna variant of the module, ensure that there are no metal objects [close to the antenna](#antenna-considerations).

{% include diagrams/s2-module-mounting.svg title="S2 Module mounting, exploded from top to bottom: four 12mm M2.5 nylon screws pass through the housing and the S2 Module into four 6mm nylon standoffs on the host PCB, and four 4mm M2.5 nylon screws fix the standoffs from under the host PCB. Pogo pin contacts on the host PCB sit under the module." %}

If mounted to a PCB, it is possible to interface with all of the module power and IO connections using spring loaded pogo pins which press against the gold pads on the bottom of the module. If using the included 6mm standoffs, the following pogo pins are suitable:

- [Mill Max spring-loaded pin with a standard tail](https://www.mill-max.com/products/discrete-spring-loaded-pins/spring-loaded-pin-with-standard-tail/0985)
- [Mill Max surface mount spring-loaded pin](https://www.mill-max.com/products/discrete-spring-loaded-pins/surface-mount-spring-loaded-pin/0951/0951-0-15-20-71-14-11-0)

## Labeling

The position of the pre-attached IMEI label is shown below. The label displays the IMEI in both text and QR code format as shown:

{% include diagrams/s2-module-labeling.svg title="S2 Module labelling: the IMEI label, with the IMEI digits and a QR code, sits on the back of the board below the S2 Module marking." %}

## Mechanical dimensions

Dimensional drawings of the module are shown below.

[![Silicon Witchery S2 Module Mechanical Drawing](/assets/images/s2-module-drawing.png)](/assets/files/s2-module-drawing.pdf)

## Ordering information

The S2 Module is available in the following SKUs:

| Description | Part number | Package quantity |
|-------------|:-----------:|:----------------:|
| S2 Module with integrated antenna          | [S2-MODULE](https://www.digikey.com/en/products/detail/silicon-witchery/S2-MODULE/27621234)         | 1
| S2 Module with external antenna connectors | [S2-MODULE-EXT-ANT](https://www.digikey.com/en/products/detail/silicon-witchery/S2-MODULE-EXT-ANT/27621233) | 1

### Cables, antennas and batteries

DigiKey sells the S2 and every part linked below, so a whole project fits in one DigiKey order. DigiKey ships an order free once it passes the free-shipping threshold for your region. Each [S2 example](/pages/superstack/examples) lists the sensors and cables it needs, with DigiKey links.

| S2 connector | Mates with | Ready-made cables and parts |
|--------------|------------|-----------------------------|
| PORTA, PORTB, PORTE, PORTF: JST SH 4-pin, 1.0mm pitch (SM04B-SRSS-TB) | Any Stemma QT or Qwiic cable | [100mm cable](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4210/10230021), [cable to male header pins](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4209/10230003), [cable to female jumper sockets](https://www.digikey.com/en/products/detail/adafruit-industries-llc/4397/10824270)
| PORTC, PORTD: JST SH 7-pin, 1.0mm pitch (SM07B-SRSS-TB) | [JST SHR-07V-S-B housing](https://www.digikey.com/en/products/detail/jst-sales-america-inc/SHR-07V-S-B/759871) | [JST ASSHSSH28K152 pre-crimped leads](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASSHSSH28K152/6009452), one per pin. They push into the housing with no crimp tool
| Power port: JST PH 3-pin, 2.0mm pitch (S3B-PH-SM4-TB) | [JST PHR-3 housing](https://www.digikey.com/en/products/detail/jst-sales-america-inc/PHR-3/527357) | [JST ASPHSPH24K102 pre-crimped leads](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASPHSPH24K102/9918854), one per pin
| Battery port: JST PH 2-pin, 2.0mm pitch (S2B-PH-SM4-TB) | [JST PHR-2 housing](https://www.digikey.com/en/products/detail/jst-sales-america-inc/PHR-2/608607), or a single-cell lithium polymer battery with a JST PH plug | [JST ASPHSPH24K102 pre-crimped leads](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASPHSPH24K102/9918854), one per pin
| LTE and GPS antenna connectors on S2-MODULE-EXT-ANT: U.FL | The antennas in [External antenna variant](#external-antenna-variant) | 

Batteries with a JST PH plug don't all use the same polarity. Before plugging one in, check that its positive wire goes to pin 1, V<sub>BATT</sub>, as the [pinout](#pinout) shows.

## Compliance

### Approved bands

Approved bands for the nRF9151 SiP are listed within [Nordic's documentation](https://docs.nordicsemi.com/bundle/ps_nrf9151/page/regulatory_information.html)

### nRF9151 SiP certification

The nRF9151 SiP is certified to FCC and ISED rules, as FCC ID 2ANPO00NRF9151 and IC 24529-NRF9151. These certifications cover the SiP, not the S2 Module. A product that hosts the SiP must still meet FCC Part 15 Subpart B.

---

## Terms of purchase

The S2 Module and related software or hardware have not been approved for life-sustaining or other applications where failure may cause harm to human life, health, or damage to property or equipment. Additionally, they have not been designed according to any critical standards in order to guarantee performance or accuracy. No responsibility is assumed by Silicon Witchery for its use, nor for any infringements of patents or other rights of third parties that may result from its use. These specifications are subject to change without notice.

No liability is held by Silicon Witchery for any delay or failure in performance arising as a result of any occurrence beyond its reasonable control, including but not limited to, capacity constraints, accident, act of God, labor disputes, civil commotion, war, medical outbreak, unanticipated manufacturing problems, shortage of energy, raw materials or other supplies, requirements or acts of any government or agency thereof, including trade embargoes or medical quarantines, judicial action and/or failure or delays in transportation.

Purchasing parties agree to take responsibility that any delivered hardware, software, documentation and/or other materials, tangible or otherwise, shall not be consigned, transferred, re-exported or sold to any party or person in any way that does not adhere to the most current Export Control Regulations (“Regulations”) of the European Union Dual Use Regulations, and the Export Administration Regulations of the United States of America.

Silicon Witchery may hold back from delivering goods, services, or any other materials in its position, if it suspects they may be used outside the accordance of these Regulations.

The Purchasing Parties agree to indemnify and hold harmless Silicon Witchery against any damages, costs, losses, and/or liabilities arising out of any non-compliance with Regulations.

---

## Let us build it for you

Silicon Witchery designs IoT devices, with LTE-M cellular and Bluetooth at its core. We take your product from the first schematic to final testing at the lab, down to the antenna, firmware and power budget. When our S1 or S2 module fits, we can build on it to save you time.

[Book a free 30-minute call](https://cal.com/siliconwitchery/30min){: .btn .btn-purple}
[IoT product development services](https://www.siliconwitchery.com/services){: .btn}

You get a written proposal and price before any work starts.
