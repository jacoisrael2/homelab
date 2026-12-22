# wake-on-lan

Small gateway that powers on a lab server with one click. It serves a status page
(online / offline) and a button that sends a Wake-on-LAN magic packet. It is exposed
on the LAN only and shown as a tile in the Homarr dashboard.

- Runs with `hostNetwork` so the broadcast frame reaches the physical LAN
  (a pod network would not forward it).
- Status is a TCP check against the target, not ICMP, so it needs no extra privileges.
- Delivered by Flux from `k8s/`.

## Target configuration

The MAC address and IP of the target are not stored in the repository. Create the
secret once:

```sh
kubectl -n wake-on-lan create secret generic wol-target \
  --from-literal=WOL_MAC=aa:bb:cc:dd:ee:ff \
  --from-literal=WOL_HOST=192.0.2.10 \
  --from-literal=WOL_BROADCAST=192.0.2.255
```

## Endpoints

| Path | Purpose |
|---|---|
| `/` | Status page with the power-on button |
| `POST /wake` | Sends the magic packet. Ignored if the host is already up, rate limited, and rejected unless same-origin and addressed to an allowed host (`WOL_ALLOWED_HOSTS`) |
| `/status` | `{"up": true|false}` |

The target needs Wake-on-LAN enabled in its firmware (often "Wake on PCI-E / LAN")
and a NIC that keeps link power while off.
