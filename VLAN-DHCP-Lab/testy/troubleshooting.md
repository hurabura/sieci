# Troubleshooting Guide - Rozwiązywanie problemów

## Najczęstsze problemy i rozwiązania

---

## Problem 1: Komputer nie otrzymuje IP z DHCP

### Objawy:
- Komputer ma adres 169.254.x.x (APIPA)
- `ipconfig` pokazuje "Media disconnected"
- Brak komunikacji z siecią

### Możliwe przyczyny:

#### 1.1 Nieprawidłowy PVID na porcie
**Diagnoza:**
```routeros
# Na MikroTik - sprawdź logi DHCP
/log print where topics~"dhcp"
```

Na D-Link: **L2 Features → VLAN → 802.1Q PVID Setting**

**Rozwiązanie:**
- Sprawdź, czy PVID portu odpowiada VLAN-owi (np. port 2 → PVID=10)
- Ustaw poprawny PVID na przełączniku D-Link

#### 1.2 DHCP Server nie działa
**Diagnoza:**
```routeros
/ip dhcp-server print
# Sprawdź kolumnę "disabled" - musi być "no"
```

**Rozwiązanie:**
```routeros
/ip dhcp-server set [find name=dhcp10] disabled=no
```

#### 1.3 Brak lease pool (pula wyczerpana)
**Diagnoza:**
```routeros
/ip dhcp-server lease print
/ip pool print
```

**Rozwiązanie:**
```routeros
# Zwiększ pulę adresów
/ip pool set [find name=pool10] ranges=192.168.10.100-192.168.10.250
```

#### 1.4 Firewall blokuje DHCP
**Diagnoza:**
```routeros
/ip firewall filter print
# Szukaj reguł blokujących UDP port 67-68
```

**Rozwiązanie:**
```routeros
# Dodaj regułę zezwalającą na DHCP
/ip firewall filter
add chain=input protocol=udp dst-port=67-68 action=accept place-before=0 comment="Allow DHCP"
```

---

## Problem 2: Ping do gateway nie przechodzi

### Objawy:
- `ping 192.168.10.1` → Request timed out
- Komputer ma prawidłowy IP z DHCP

### Możliwe przyczyny:

#### 2.1 Firewall blokuje ICMP
**Diagnoza:**
```routeros
/ip firewall filter print
# Szukaj reguł blokujących protocol=icmp chain=input
```

**Rozwiązanie:**
```routeros
# Zezwól na ICMP (ping) do routera
/ip firewall filter
add chain=input protocol=icmp action=accept place-before=0 comment="Allow ping to router"
```

#### 2.2 Źle skonfigurowany VLAN na trunk
**Diagnoza:**
- Sprawdź, czy VLAN jest tagged na portach trunk (D-Link port 1, TP-Link port 1 i 2)

**Rozwiązanie D-Link:**
- **L2 Features → VLAN → 802.1Q VLAN → VLAN Config**
- Upewnij się, że port 1 ma **Tagged** dla VLAN 10, 20, 30

**Rozwiązanie TP-Link:**
- **VLAN → 802.1Q VLAN → VLAN Config**
- Upewnij się, że port 1 i 2 mają **Tagged** dla VLAN 10, 20, 30

---

## Problem 3: VLAN hopping (urządzenie w VLAN 20 widzi VLAN 30)

### Objawy:
- Komputer w VLAN 20 może pingować urządzenia w VLAN 30
- Brak izolacji między VLAN-ami

### Możliwe przyczyny:

#### 3.1 Brak Ingress Filtering
**Rozwiązanie D-Link:**
- **L2 Features → VLAN → 802.1Q Advanced → Ingress Checking**
- Ustaw: **Enable** dla wszystkich portów

**Rozwiązanie TP-Link:**
- **VLAN → 802.1Q VLAN → Port Config**
- **Ingress Filtering:** Enable dla portów 1 i 2

#### 3.2 Źle skonfigurowane Frame Types
**Rozwiązanie D-Link:**
- **L2 Features → VLAN → 802.1Q Advanced → Port Settings**
- Porty access (2, 3, 4, 5): **Admit Untagged Only**
- Port trunk (1): **Admit All** lub **Admit Tagged Only**

#### 3.3 Brak reguł firewall na MikroTik
**Diagnoza:**
```routeros
/ip firewall filter print
# Sprawdź, czy są reguły blokujące in-interface=vlan20 out-interface=vlan30
```

**Rozwiązanie:**
```routeros
/ip firewall filter
add chain=forward in-interface=vlan20 out-interface=vlan30 action=drop comment="Block VLAN20 -> VLAN30"
add chain=forward in-interface=vlan30 out-interface=vlan20 action=drop comment="Block VLAN30 -> VLAN20"
```

---

## Problem 4: Brak dostępu do Internetu (NAT nie działa)

### Objawy:
- Ping do gateway działa: `ping 192.168.20.1` ✅
- Ping do Internetu nie działa: `ping 8.8.8.8` ❌
- `tracert 8.8.8.8` zatrzymuje się na gateway

### Możliwe przyczyny:

#### 4.1 Brak NAT (masquerade)
**Diagnoza:**
```routeros
/ip firewall nat print
# Sprawdź, czy jest reguła: action=masquerade out-interface=ether1
```

**Rozwiązanie:**
```routeros
/ip firewall nat
add chain=srcnat out-interface=ether1 action=masquerade comment="NAT for Internet"
```

#### 4.2 DHCP Client nie otrzymał IP z WAN
**Diagnoza:**
```routeros
/ip dhcp-client print detail
# Status powinien być: bound
```

**Rozwiązanie:**
```routeros
# Wymuszenie odnowienia DHCP
/ip dhcp-client renew [find interface=ether1]

# Jeśli nie działa, sprawdź kabel i połączenie ether1
```

#### 4.3 Brak default route
**Diagnoza:**
```routeros
/ip route print
# Sprawdź, czy jest trasa: 0.0.0.0/0 (default gateway)
```

**Rozwiązanie:**
```routeros
# Zwykle DHCP Client dodaje automatycznie
# Jeśli nie ma, dodaj ręcznie:
/ip route
add dst-address=0.0.0.0/0 gateway=<IP_GATEWAY_WAN>
```

#### 4.4 DNS nie działa
**Diagnoza:**
```bash
# Z komputera klienckiego
ping 8.8.8.8      # ✅ działa (IP)
ping google.com   # ❌ nie działa (domena)
```

**Rozwiązanie:**
```routeros
# Sprawdź serwery DNS w sieci DHCP
/ip dhcp-server network print

# Upewnij się, że dns-server=8.8.8.8,8.8.4.4
/ip dhcp-server network set [find address=192.168.20.0/24] dns-server=8.8.8.8,8.8.4.4
```

---

## Problem 5: Brak dostępu do GUI przełącznika po zmianie VLAN

### Objawy:
- Nie można się połączyć z http://192.168.0.1 (D-Link/TP-Link)
- Timeout w przeglądarce

### Możliwe przyczyny:

#### 5.1 Komputer jest w innym VLAN niż Management VLAN
**Rozwiązanie:**
1. Podłącz komputer do portu **Untagged VLAN 1** (np. D-Link port 6-16)
2. Ustaw IP komputera: **192.168.0.100/24**
3. Połącz się: **http://192.168.0.1**

#### 5.2 Management VLAN został zmieniony
**Rozwiązanie TP-Link:**
- Jeśli skonfigurowałeś Management VLAN (np. VLAN 10):
  1. Ustaw IP komputera: **192.168.10.100/24**
  2. Połącz się: **http://192.168.10.2** (nowy IP przełącznika)

#### 5.3 Reset do ustawień fabrycznych
**D-Link DGS-1211-16P:**
1. Odłącz zasilanie
2. Przytrzymaj przycisk **Reset** (z tyłu)
3. Podłącz zasilanie (trzymając Reset)
4. Czekaj 10 sekund, puść Reset
5. Komputer: IP **192.168.0.100/24**, połącz się: **http://192.168.0.1**

**TP-Link T1500G-10PS:**
- Analogicznie jak D-Link

---

## Problem 6: Port trunk nie przekazuje wszystkich VLAN-ów

### Objawy:
- VLAN 10 działa ✅
- VLAN 20 i 30 nie działają ❌
- Ping przez trunk tylko w jednym VLAN-ie

### Możliwe przyczyny:

#### 6.1 VLAN nie są skonfigurowane jako Tagged na trunk
**Diagnoza D-Link:**
- **L2 Features → VLAN → 802.1Q VLAN → VLAN List**
- Sprawdź, czy port 1 jest w kolumnie **Tagged** dla VLAN 10, 20, 30

**Rozwiązanie:**
- Edytuj każdy VLAN (10, 20, 30)
- Dodaj port 1 do **Tagged Ports**

#### 6.2 Ingress Filtering blokuje ramki
**Rozwiązanie:**
- Wyłącz tymczasowo Ingress Filtering na porcie trunk
- D-Link: **L2 Features → VLAN → 802.1Q Advanced → Ingress Checking → Disable**
- TP-Link: **VLAN → Port Config → Ingress Filtering → Disable** dla portów 1, 2

#### 6.3 Źle skonfigurowany VLAN na drugim końcu trunk
**Rozwiązanie:**
- Sprawdź konfigurację VLAN na obu przełącznikach (D-Link i TP-Link)
- Upewnij się, że oba mają VLAN 10, 20, 30 jako **Tagged** na portach trunk

---

## Problem 7: Zarządzanie MikroTik nie działa z VLAN 10

### Objawy:
- Winbox nie łączy się z 192.168.10.1
- WebFig timeout

### Możliwe przyczyny:

#### 7.1 IP Service ograniczony do innej sieci
**Diagnoza:**
```routeros
/ip service print
# Sprawdź kolumnę "Address" - czy zawiera 192.168.10.0/24?
```

**Rozwiązanie:**
```routeros
/ip service
set winbox address=192.168.10.0/24
set www address=192.168.10.0/24
```

#### 7.2 Firewall blokuje dostęp z VLAN 10
**Diagnoza:**
```routeros
/ip firewall filter print
# Szukaj reguł blokujących in-interface=vlan10 chain=input
```

**Rozwiązanie:**
```routeros
# Usuń regułę blokującą VLAN 10
/ip firewall filter remove [find in-interface=vlan10 chain=input]
```

#### 7.3 Łączenie się przez MAC (obejście)
**Rozwiązanie:**
1. Uruchom Winbox
2. Zakładka **Neighbors**
3. Kliknij adres **MAC** routera (nie IP)
4. Zaloguj się → masz dostęp niezależnie od VLAN

---

## Problem 8: DHCP Server lease nie są odnawiane

### Objawy:
- Komputery tracą IP po upływie lease time
- Muszą ręcznie odnawiać (`ipconfig /renew`)

### Możliwe przyczyny:

#### 8.1 Zbyt krótki lease time
**Diagnoza:**
```routeros
/ip dhcp-server print
# Sprawdź kolumnę "Lease Time"
```

**Rozwiązanie:**
```routeros
# Zwiększ lease time (np. do 24h)
/ip dhcp-server set [find name=dhcp10] lease-time=1d
```

#### 8.2 Firewall blokuje odnowienie DHCP
**Rozwiązanie:**
```routeros
# Zezwól na DHCP Renew/Rebind
/ip firewall filter
add chain=input protocol=udp dst-port=67-68 action=accept place-before=0 comment="Allow DHCP"
```

---

## Narzędzia diagnostyczne

### Na MikroTik:

```routeros
# Logi systemowe
/log print

# Logi DHCP
/log print where topics~"dhcp"

# Statystyki firewall (ile pakietów zablokowanych)
/ip firewall filter print stats

# Aktywne lease DHCP
/ip dhcp-server lease print

# Routing table
/ip route print

# Torch (analiza ruchu na interfejsie)
/tool torch interface=vlan20
```

### Na komputerze (Windows):

```cmd
# Konfiguracja sieci
ipconfig /all

# Odnowienie DHCP
ipconfig /release
ipconfig /renew

# Tablica ARP
arp -a

# Routing table
route print

# Traceroute
tracert 8.8.8.8

# Testowanie DNS
nslookup google.com
```

### Na komputerze (Linux):

```bash
# Konfiguracja sieci
ip addr show

# Odnowienie DHCP
sudo dhclient -r
sudo dhclient

# Routing table
ip route show

# Traceroute
traceroute 8.8.8.8

# Testowanie DNS
dig google.com
```

---

## Checklist diagnostyczny

Gdy coś nie działa, przejdź krok po kroku:

1. ☐ Czy kable są podłączone? (LED portu świeci)
2. ☐ Czy VLAN jest utworzony na wszystkich urządzeniach?
3. ☐ Czy porty trunk mają **Tagged** dla wszystkich VLAN?
4. ☐ Czy porty access mają poprawny **PVID**?
5. ☐ Czy DHCP Server jest włączony? (`disabled=no`)
6. ☐ Czy pula DHCP ma wolne adresy?
7. ☐ Czy firewall nie blokuje DHCP (UDP 67-68)?
8. ☐ Czy NAT jest skonfigurowany? (masquerade)
9. ☐ Czy DHCP Client otrzymał IP z WAN? (status=bound)
10. ☐ Czy default route istnieje? (`/ip route print`)

---

## Kontakt i wsparcie

Jeśli problem nadal występuje:
1. Zapisz logi: `/log print` (MikroTik)
2. Zrób backup konfiguracji
3. Zgłoś problem prowadzącemu lub na forum MikroTik

**Forum MikroTik:** https://forum.mikrotik.com  
**Wiki MikroTik:** https://wiki.mikrotik.com

---

**Autor:** Materiały dydaktyczne ZSZiP Krościenko  
**Data:** 2025-11-12  
**Wersja:** 1.0
