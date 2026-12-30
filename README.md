# CurtainControl initial Python system

The initial FastAPI system is implemented. See [setup and API instructions](docs/initial-system.md) and the [four-iteration PACR implementation report](curtain_control_implementation.md). The seven numbered development milestones are not yet accepted; the latest initial-system verification passed 31 tests.

Start with the [program specification](curtain_control_spec.md) and [documentation index](docs/README.md). See the [milestones and tasks index](docs/milestones.md) for the seven-milestone roadmap and [HUMANS.md](HUMANS.md) for collaboration and defaults.

## Set up ser2net on Raspberry Pi

The Pi owns the USB-to-RS485 adapter; CurtainControl's planned real-mode backend connects over raw TCP. The initial FastAPI system does not connect to the gateway yet. This procedure uses direct TCP from an authorized computer on a restricted LAN; it does not require an SSH tunnel.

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

5. **Identify the serial device and TCP port.** On Raspberry Pi OS, install `ser2net` and inspect the service, its config file, and the current listeners:

   ```bash
   sudo apt update
   sudo apt install ser2net
   ip -4 addr show
   ls -l /dev/ttyUSB0 /dev/serial/by-id/ /dev/serial/by-path/
   systemctl cat ser2net.service
   sudo ss -ltnp | grep ser2net
   ```

   Check the service's `ExecStart` for `-c` and any environment file that sets `CONFFILE`. A common 4.x path is `/etc/ser2net/ser2net.yaml`. In that file, match the `connector:` for `/dev/ttyUSB0` (or its `by-id` or `by-path` link) to the `accepter:` in the **same connection block**. `ss` shows the active TCP listeners, but it cannot tell you which one maps to the adapter. Use the existing raw TCP mapping if present; otherwise choose a free TCP port, such as `2000`. Check all listeners with `sudo ss -ltnp` before assigning a new port. Do not add a duplicate port or a second mapping for the same adapter.

6. **Configure direct LAN access.** Back up the active YAML file, then edit the existing SDN connection or add the following `ser2net` 4.x block. Substitute the Pi's LAN IP from `ip -4 addr show` and the port selected in step 5, if they differ from `192.168.1.89` and `2000`. Use a DHCP reservation or a static LAN address so the bind address stays valid after reboot. Remove or disable unused sample connections. See the [`ser2net.yaml` manual](https://manpages.debian.org/bookworm/ser2net/ser2net.yaml.5.en.html) for packaged-version details. Do not paste YAML into an older `ser2net.conf` file.

   ```yaml
    connection: &curtain_sdn {
       accepter: 'tcp,192.168.1.89,2000',
       connector: 'serialdev,/dev/ttyUSB0,4800o81,local',
       options: {max-connections: 1, kickolduser: false}
    }
   ```

   Raw TCP has no authentication or encryption. **Before starting or restarting ser2net**, restrict the selected port in the Pi's firewall to the IP addresses of authorized client computers. The single-client limit prevents concurrent sessions; it does not authorize clients. Do not bind to all interfaces or forward this port through your router. Do not enable direct LAN access if you cannot restrict the port.

   For reliable boot configuration, prefer the exact `/dev/serial/by-id/...` link that resolves to `/dev/ttyUSB0`; numbering can change if other USB serial devices are attached. If there is no unique `by-id` link, use a verified `by-path` link or administrator-managed alias. The serial format is 4800 baud, 8 data bits, odd parity, and one stop bit. Leave flow control disabled and omit Telnet/RFC 2217, banners, and open/close strings. Use an isolated two-wire RS-485 adapter that supports automatic direction control, or verify the vendor-specific direction setup separately.

7. **Enable ser2net at boot.** Exit picocom first. If the legacy Node service uses the same adapter, stop it and disable its autostart as part of the cutover (`sudo systemctl disable --now nodecurtain.service`). Then apply and verify the gateway configuration:

   ```bash
   sudo systemctl enable ser2net.service
   sudo systemctl restart ser2net.service
   systemctl is-enabled ser2net.service
   systemctl status ser2net.service --no-pager
   sudo journalctl -u ser2net.service -n 30 --no-pager
   sudo ss -ltnp | grep ser2net
   ```

   Expect `enabled`, an active service, and a listener on the configured address, such as `192.168.1.89:2000` for direct LAN access, not a wildcard address. At boot, ser2net starts listening; it normally opens the configured serial device only when a client connects. A listening socket does not prove the adapter can open or that a Somfy node responds. Do not send arbitrary test bytes to an installed bus. The approved read-only exchange and on-wire checks are separate [SI06 acceptance requirements](docs/Ser2netSpec.md#use).

8. **Connect directly from another computer.** From a computer allowed by the Pi's firewall, use the Pi's LAN IP and the TCP port from step 6 (`192.168.1.89:2000` in this example). 

View communication with telnet.  Assume curtain pi URL is 192.168.1.89 with ser2net port 2000:
   ```cmd
   telnet 192.168.1.89 2000
   ```
Check TCP reachability from Windows PowerShell:

   ```powershell
   Test-NetConnection -ComputerName 192.168.1.89 -Port 2000
   ```

   `TcpTestSucceeded : True` means the TCP port was reachable, not that the serial adapter opened or that a motor replied. Set the future real-mode client's `gateway.host` and `gateway.port` to the same LAN endpoint. Do not add these settings to the initial-system YAML profile.

9. **Optional: verify a read-only SDN exchange from the client.** On an approved read-only rig, confirm the stationary Front Door motor at `0x065F07` and confirm that the source address `0x0000A5` is unused, as in step 4. Close picocom and any other gateway client, and wait for the bus to be idle. Run this in Windows PowerShell on the authorized computer. It sends the same binary `GET_MOTOR_POSITION` fixture once, prints the returned bytes, and closes the connection without retrying:

   ```powershell
   $gatewayHost = '192.168.1.89'
   $gatewayPort = 2000
   [byte[]]$request = 0xF3,0xF4,0xFD,0x00,0x00,0xA5,0xF8,0xA0,0xF9,0x06,0x1A
   $client = [Net.Sockets.TcpClient]::new()
   $reply = [Collections.Generic.List[byte]]::new()

   try {
      if (-not $client.ConnectAsync($gatewayHost, $gatewayPort).Wait(2000)) {
         throw 'TCP connection timed out.'
      }
      $stream = $client.GetStream()
      $stream.WriteTimeout = 1000
      $stream.Write($request, 0, $request.Length)
      'TX: ' + [BitConverter]::ToString($request).Replace('-', ' ')

      $timer = [Diagnostics.Stopwatch]::StartNew()
      $frameLength = 0
      while ($reply.Count -lt 32 -and $timer.ElapsedMilliseconds -lt 1000) {
         $stream.ReadTimeout = [Math]::Max(1, 1000 - $timer.ElapsedMilliseconds)
         $value = $stream.ReadByte()
         if ($value -eq -1) { break }
         $reply.Add([byte]$value)
         if ($reply.Count -eq 2) { $frameLength = ($reply[1] -bxor 0xFF) -band 0x3F }
         if ($frameLength -ge 11 -and $reply.Count -eq $frameLength) { break }
      }
   } catch {
      Write-Warning $_.Exception.Message
   } finally {
      $client.Close()
   }

   if ($reply.Count) {
      'RX: ' + [BitConverter]::ToString($reply.ToArray()).Replace('-', ' ')
   } else {
      'RX: no bytes received'
   }

   
   ```

   The expected `POST_MOTOR_POSITION` reply starts with wire byte `F2`. For a valid result, compare the complete reply, motor address, and checksum with the approved fixture or independent bus evidence; a timeout, partial frame, or echoed request is not a pass. This manual probe does not replace the production backend and on-wire checks required for [SI06](docs/Ser2netSpec.md#use).

The instructions below describe the retained legacy Node.js system.
