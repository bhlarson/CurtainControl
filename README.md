# CurtainControl initial Python system

The initial FastAPI system is implemented. See [setup and API instructions](docs/initial-system.md) and the [four-iteration PACR implementation report](curtain_control_implementation.md). The seven numbered development milestones are not yet accepted; the latest initial-system verification passed 31 tests.

Start with the [program specification](curtain_control_spec.md) and [documentation index](docs/README.md). See the [milestones and tasks index](docs/milestones.md) for the seven-milestone roadmap and [HUMANS.md](HUMANS.md) for collaboration and defaults.

## Set up ser2net on Raspberry Pi

The Pi owns the USB-to-RS485 adapter; CurtainControl's planned real-mode backend connects over raw TCP. The initial FastAPI system does not connect to the gateway yet. For a safe default, keep the raw listener on loopback, including when the development client runs on another machine.

1. Connect the USB-to-RS485 adapter. This setup uses a [Gearmo US-422i](https://www.gearmo.com/shop/usb-to-rs485-rs422-isolated-industrial-serial-adapter/). Confirm the adapter is `/dev/ttyUSB0` before using that path below.
2. For the optional direct serial check, install picocom on the Pi:

   ```bash
   sudo apt update
   sudo apt install picocom
   ```

3. Check permissions with `ls -l /dev/ttyUSB0` and `id -nG`. If the adapter belongs to `dialout` and your account lacks access, have an administrator run `sudo usermod -aG dialout "$USER"` from your login shell, then reconnect your SSH session.

4. **Optional: request a motor position with picocom.** On an approved read-only rig, confirm the [Front Door motor](curtains.yaml#L9) is stationary at SDN address `0x065F07` and that the query's source address `0x0000A5` is unused. Before opening picocom, close any competing serial client; if the legacy Node or ser2net service is using the adapter, stop it for the authorized test window.

   In Bash on the Pi, create the binary `GET_MOTOR_POSITION` request and start picocom at 4800 baud, 8 data bits, odd parity, one stop bit (the default), and no flow control:

   ```bash
   query=$(mktemp) &&
     printf '\xF3\xF4\xFD\x00\x00\xA5\xF8\xA0\xF9\x06\x1A' > "$query" &&
     printf 'File to send: %s\n' "$query" &&
     picocom -b 4800 --databits 8 --parity o --flow n --send-cmd cat /dev/ttyUSB0
   ```

   Press **Ctrl+A**, then **Ctrl+S**, and enter the printed path to send the file once. Do not paste hex into the serial terminal: that sends text instead of the 11 binary bytes. The expected reply is a binary `POST_MOTOR_POSITION` frame (first wire byte `F2`); terminal output alone does not validate the reply. Press **Ctrl+A**, then **Ctrl+X** to exit and release the adapter, then run `rm -- "$query"` in the same shell. This check bypasses ser2net and cannot satisfy [SI06 gateway acceptance](docs/Ser2netSpec.md#use).

5. On Raspberry Pi OS, install `ser2net`, identify the adapter by a stable device path, and check which configuration file the packaged service uses:

   ```bash
   sudo apt update
   sudo apt install ser2net
   ls -l /dev/serial/by-id/
   systemctl cat ser2net
   ```

   If the service sets `CONFFILE` through an environment file, check that file as well. A common path is `/etc/ser2net/ser2net.yaml`. Back up the configuration before editing. Do not share the adapter with the legacy Node.js service or another serial client. Use an isolated two-wire RS-485 adapter that supports automatic direction control, or verify the vendor-specific direction setup separately.

6. In the active configuration, add a connection using the following `ser2net` 4.x syntax and replace the device placeholder. Remove or disable any sample listeners you do not intend to expose. See the [`ser2net.yaml` manual](https://manpages.debian.org/bookworm/ser2net/ser2net.yaml.5.en.html) for packaged-version details.

   ```yaml
   connection: &curtain_sdn
     accepter: tcp,127.0.0.1,2000
     connector: serialdev,/dev/serial/by-id/REPLACE_WITH_ADAPTER_ID,4800o81,local
     options:
       max-connections: 1
       kickolduser: false
   ```

   This selects 4800 baud, odd parity, 8 data bits, and one stop bit. Leave flow control disabled and omit Telnet/RFC 2217, banners, and open/close strings so the stream carries only application bytes. If there is no `by-id` link, use a verified stable `by-path` link or an administrator-managed alias rather than guessing the port.

7. Start and verify the service on the Pi:

   ```bash
   sudo systemctl enable ser2net
   sudo systemctl restart ser2net
   systemctl status ser2net --no-pager
   sudo journalctl -u ser2net -n 30 --no-pager
   ss -ltn 'sport = :2000'
   ```

   Confirm that the listener is on `127.0.0.1:2000`, not a wildcard address. A listening socket does not prove the adapter can open or that a Somfy node responds. Do not send arbitrary test bytes to an installed bus. The approved read-only exchange and on-wire checks are separate [SI06 acceptance requirements](docs/Ser2netSpec.md#use).

8. For authorized remote development, use SSH local forwarding rather than exposing the raw TCP listener. Run this on the client, replacing the destination with the Pi's SSH login:

   ```bash
   ssh -N -L 127.0.0.1:2000:127.0.0.1:2000 pi-user@pi-host
   ```

   Once the real-mode client is implemented, set `gateway.host` to `127.0.0.1` and `gateway.port` to `2000` in its full configuration, whether colocated or using this tunnel. Use the [gateway configuration contract](docs/Ser2netSpec.md#interface) for deadlines. Do not add these settings to the initial-system YAML profile.

The instructions below describe the retained legacy Node.js system.

# CurtainControl?Node.js control of Somfy SDN curtains and keypads??
1) log into the raspberry pi with putty?
2) install node.js into raspberry pi?	
	>wget http://node-arm.herokuapp.com/node_latest_armhf.deb
	>sudo dpkg -i node_latest_armhf.deb
3) copy node project to raspberry pi path "/home/pi/CurtainControl" with winscp
3  alt) sync project from git:
# create source code archive  
> git clone https://github.com/bhlarson/CurtainControl.git  
> cd CurtainControl
# sync with github repository after archive created  
> git pull origin master
# update dependencies  
> nmp update
#  install and build serialport
> npm install serialport --unsafe-perm --build-from-source  
4) execute project with debugger
>node RemoteDebug.js server.js
5) execute project
>node server.js
6) auto start:?	
	a) Log into to pi as root in putty?
	b) Copy  �nodecurtain.service� to /etc/system/system	
	c) Enable and start:
		$  sudo systemctl enable nodecurtain.service
		$  sudo systemctl restart nodecurtain.service
		$  sudo systemctl disable nodecurtain.service
		$ ps aux
7) Console out logged to "/var/log/syslog" startup logged to "/var/log/messages"??Create mysql datbase:????

Notes: Set timezone: >sudo dpkg-reconfigure tzdata?Reboot: >sudo reboot
>ps <- list running processes
> pidof node  <-  node process id
