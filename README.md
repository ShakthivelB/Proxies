# Python Proxy + ProxyChains + Tor Networking Lab

A hands-on networking project to understand how forward proxies, SOCKS proxies, ProxyChains, DNS routing, HTTPS tunnelling, and Tor work together.

This project starts with a small Python HTTP/HTTPS proxy and then extends the lab by routing applications through ProxyChains and Tor.

## Project Goal

The goal is not just to "use a proxy", but to understand the traffic flow:

```text
Application
   |
   v
Proxy / ProxyChains
   |
   v
Tor SOCKS5 Proxy
   |
   v
Tor Circuit
   |
   v
Internet
```

## What This Project Teaches

- TCP sockets and listening ports
- Forward proxy architecture
- HTTP request forwarding
- HTTPS `CONNECT` tunnelling
- HTTP proxy vs SOCKS5 proxy
- ProxyChains
- Tor SOCKS5 service on `127.0.0.1:9050`
- DNS routing with `proxy_dns`
- Traffic verification with `curl`
- Basic troubleshooting

## Repository Structure

```text
python-proxy-tor-lab/
├── proxy.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Architecture

### 1. Direct Connection

```text
curl / Firefox
      |
      v
   Website
```

### 2. Python Forward Proxy

```text
curl / Firefox
      |
      v
127.0.0.1:8080
      |
      v
 Python Proxy
      |
      v
   Website
```

### 3. ProxyChains + Tor

```text
Application
    |
    v
ProxyChains
    |
    v
127.0.0.1:9050
    |
    v
Tor SOCKS5
    |
    v
Guard Relay
    |
    v
Middle Relay
    |
    v
Exit Relay
    |
    v
Website
```

## Part 1 — Run the Python Proxy

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/python-proxy-tor-lab.git
cd python-proxy-tor-lab
```

Run:

```bash
python3 proxy.py
```

Expected output:

```text
[+] Python proxy listening on 127.0.0.1:8080
```

Test HTTP:

```bash
curl -x http://127.0.0.1:8080 http://example.com
```

Test HTTPS:

```bash
curl -x http://127.0.0.1:8080 https://example.com
```

For HTTPS, the browser or `curl` sends a request similar to:

```text
CONNECT example.com:443 HTTP/1.1
```

The Python proxy creates a TCP tunnel instead of decrypting HTTPS traffic.

## Part 2 — Install ProxyChains

On Debian/Ubuntu/Kali/Linux Mint:

```bash
sudo apt update
sudo apt install proxychains4 -y
```

Check which config ProxyChains is using by running:

```bash
proxychains4 curl https://example.com
```

On some systems the config is:

```text
/etc/proxychains.conf
```

On others it may be:

```text
/etc/proxychains4.conf
```

Always edit the path shown by ProxyChains itself.

## Part 3 — Install Tor

```bash
sudo apt install tor -y
sudo systemctl start tor
```

Check status:

```bash
sudo systemctl status tor
```

Check whether Tor is listening on port 9050:

```bash
ss -ltn | grep 9050
```

Expected:

```text
127.0.0.1:9050
```

## Part 4 — Configure ProxyChains for Tor

Open your ProxyChains config:

```bash
sudo nano /etc/proxychains.conf
```

Recommended settings:

```text
dynamic_chain
proxy_dns

tcp_read_time_out 15000
tcp_connect_time_out 8000

[ProxyList]
socks5 127.0.0.1 9050
```

### Why `dynamic_chain`?

`dynamic_chain` skips unavailable proxies and uses the working ones.

`strict_chain` requires every configured proxy to work in the exact listed order.

For a simple Tor lab, either can work with one proxy, but `dynamic_chain` is easier for experimentation.

## Part 5 — Test Tor Directly

Before using ProxyChains, test Tor's SOCKS5 service directly:

```bash
curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org
```

A working setup should return text indicating that the connection is using Tor.

## Part 6 — Test Through ProxyChains

```bash
proxychains4 curl https://check.torproject.org
```

You should see something similar to:

```text
[proxychains] Dynamic chain ... 127.0.0.1:9050 ... check.torproject.org:443 ... OK
```

## Compare Your Normal IP and Tor Exit IP

Normal connection:

```bash
curl -s https://ifconfig.me
```

Through Tor:

```bash
proxychains4 curl -s https://ifconfig.me
```

The addresses should normally be different because the website sees the Tor exit relay.

## HTTP Proxy vs SOCKS5

### HTTP Proxy

An HTTP proxy understands HTTP requests such as:

```text
GET http://example.com/ HTTP/1.1
Host: example.com
```

For HTTPS it commonly uses `CONNECT`:

```text
CONNECT example.com:443 HTTP/1.1
```

### SOCKS5 Proxy

SOCKS5 operates at a lower level. The client asks the SOCKS proxy to establish a TCP connection to a destination host and port.

Tor exposes a SOCKS proxy locally, commonly on:

```text
127.0.0.1:9050
```

## Why `proxy_dns` Matters

Without proxy-aware DNS resolution:

```text
Application
   |
   +---- DNS lookup ----> normal resolver
   |
   v
Proxy
```

With ProxyChains `proxy_dns`, hostname resolution can be handled through the proxy path instead of leaking the lookup through the normal resolver.

## Firefox Testing

For the Python proxy, configure Firefox manually:

```text
Settings
→ Network Settings
→ Manual proxy configuration

HTTP Proxy: 127.0.0.1
Port: 8080
```

For privacy-sensitive Tor browsing, use Tor Browser instead of ordinary Firefox routed through Tor. Tor Browser includes additional anti-fingerprinting and isolation protections.

## Troubleshooting

### `Cannot assign requested address`

Do not bind your local Python proxy to a random public proxy IP.

Use:

```python
LISTEN_HOST = "127.0.0.1"
```

or for LAN testing:

```python
LISTEN_HOST = "0.0.0.0"
```

### `Empty reply from server`

This usually means the destination or upstream proxy closed the connection without returning a valid HTTP response.

Test the proxy directly first:

```bash
curl -v -x http://PROXY_IP:PORT http://example.com
```

### Tor not listening

```bash
sudo systemctl restart tor
ss -ltn | grep 9050
```

### Wrong Tor proxy type

Incorrect:

```text
http 127.0.0.1 9050
```

Recommended:

```text
socks5 127.0.0.1 9050
```

## Stop Tor

```bash
sudo systemctl stop tor
```

Disable automatic startup:

```bash
sudo systemctl disable tor
```

Start it again:

```bash
sudo systemctl start tor
```

## Future Improvements

- Request and connection logging
- Destination-domain statistics
- IP allowlisting
- Proxy authentication
- SOCKS5 client support inside Python
- Upstream proxy support
- Wireshark packet analysis
- Splunk log ingestion
- Dashboard for destination hosts and ports

## Security Note

This project is intended for networking education, cybersecurity labs, and authorized testing.

Do not send passwords, personal sessions, or sensitive information through unknown public proxies.

## Author

**Shakthi**  
Cybersecurity | Networking | SOC | Python
