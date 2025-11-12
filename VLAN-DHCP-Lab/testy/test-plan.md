# Plan testów - Laboratorium VLAN i DHCP

## Cel testów
Zweryfikować poprawność konfiguracji VLAN, DHCP Server, DHCP Client, NAT i firewall.

---

## Wymagania wstępne

### Urządzenia:
- ✅ D-Link DGS-1211-16P (skonfigurowany)
- ✅ TP-Link T1500G-10PS (skonfigurowany)
- ✅ MikroTik hAP lite (skonfigurowany)
- ✅ 3 komputery testowe (Windows/Linux)
- ✅ Dostęp do Internetu przez ether1 MikroTik

### Połączenia:
```
MikroTik ether1 → Internet (WAN)
MikroTik ether2 → TP-Link port 2 (trunk)
TP-Link port 1 → D-Link port 1 (trunk)
D-Link port 2 → Komputer A (VLAN 10)
D-Link port 3 → Komputer B (VLAN 20)
D-Link port 4 → Komputer C (VLAN 30)
```

---

## TEST 1: Weryfikacja VLAN na MikroTik

### Cel:
Sprawdzić, czy interfejsy VLAN są poprawnie utworzone.

### Kroki:
1. Zaloguj się do MikroTik (Winbox lub Terminal)
2. Wykonaj komendę:
   ```routeros
   /interface vlan print
   ```

### Oczekiwany wynik:
```
Flags: X - disabled, R - running
 #    NAME    VLAN-ID  INTERFACE
 0 R  vlan10  10       ether2
 1 R  vlan20  20       ether2
 2 R  vlan30  30       ether2
```

### Kryteria sukcesu:
- ✅ 3 interfejsy VLAN (vlan10, vlan20, vlan30)
- ✅ Status: **R** (running)
- ✅ Interface: **ether2**

---

## TEST 2: Weryfikacja adresów IP

### Cel:
Sprawdzić, czy adresy IP są przypisane do interfejsów VLAN.

### Kroki:
1. Wykonaj komendę:
   ```routeros
   /ip address print
   ```

### Oczekiwany wynik:
```
 #   ADDRESS            NETWORK         INTERFACE
 0   192.168.10.1/24    192.168.10.0    vlan10
 1   192.168.20.1/24    192.168.20.0    vlan20
 2   192.168.30.1/24    192.168.30.0    vlan30
 3 D <IP_WAN>/XX        <NETWORK_WAN>   ether1
```

### Kryteria sukcesu:
- ✅ 3 adresy IP dla VLAN 10, 20, 30
- ✅ ether1 ma adres IP z DHCP (oznaczenie **D**)

---

## TEST 3: Weryfikacja DHCP Server

### Cel:
Sprawdzić, czy serwery DHCP są aktywne.

### Kroki:
1. Wykonaj komendę:
   ```routeros
   /ip dhcp-server print
   ```

### Oczekiwany wynik:
```
 #   NAME    INTERFACE  ADDRESS-POOL  DISABLED
 0   dhcp10  vlan10     pool10        no
 1   dhcp20  vlan20     pool20        no
 2   dhcp30  vlan30     pool30        no
```

### Kryteria sukcesu:
- ✅ 3 serwery DHCP (dhcp10, dhcp20, dhcp30)
- ✅ **Disabled:** no (wszystkie włączone)

---

## TEST 4: DHCP Client otrzymuje IP w VLAN 10

### Cel:
Sprawdzić, czy komputer w VLAN 10 otrzymuje adres IP z DHCP.

### Kroki:
1. Podłącz **Komputer A** do **D-Link port 2** (VLAN 10)
2. Ustaw konfigurację sieci na **DHCP** (automatyczny)
3. Sprawdź przydzielony adres IP:
   - **Windows:** `ipconfig`
   - **Linux:** `ip addr` lub `ifconfig`

### Oczekiwany wynik:
```
IP Address: 192.168.10.100-200
Subnet Mask: 255.255.255.0
Gateway: 192.168.10.1
DNS: 8.8.8.8, 8.8.4.4
```

### Weryfikacja na MikroTik:
```routeros
/ip dhcp-server lease print
```

Powinieneś zobaczyć:
```
 ADDRESS         MAC-ADDRESS        HOST-NAME  SERVER
 192.168.10.XXX  AA:BB:CC:DD:EE:FF  ComputerA  dhcp10
```

### Kryteria sukcesu:
- ✅ Komputer otrzymał IP z zakresu 192.168.10.100-200
- ✅ Gateway: 192.168.10.1
- ✅ DNS: 8.8.8.8
- ✅ Lease widoczny na MikroTik

---

## TEST 5: DHCP Client otrzymuje IP w VLAN 20

### Cel:
Sprawdzić, czy komputer w VLAN 20 otrzymuje adres IP z DHCP.

### Kroki:
1. Podłącz **Komputer B** do **D-Link port 3** (VLAN 20)
2. Ustaw konfigurację sieci na **DHCP**
3. Sprawdź przydzielony adres IP

### Oczekiwany wynik:
```
IP Address: 192.168.20.100-200
Subnet Mask: 255.255.255.0
Gateway: 192.168.20.1
DNS: 8.8.8.8, 8.8.4.4
```

### Kryteria sukcesu:
- ✅ Komputer otrzymał IP z zakresu 192.168.20.100-200
- ✅ Gateway: 192.168.20.1

---

## TEST 6: DHCP Client otrzymuje IP w VLAN 30

### Cel:
Sprawdzić, czy komputer w VLAN 30 otrzymuje adres IP z DHCP.

### Kroki:
1. Podłącz **Komputer C** do **D-Link port 4** (VLAN 30)
2. Ustaw konfigurację sieci na **DHCP**
3. Sprawdź przydzielony adres IP

### Oczekiwany wynik:
```
IP Address: 192.168.30.100-200
Subnet Mask: 255.255.255.0
Gateway: 192.168.30.1
DNS: 8.8.8.8, 8.8.4.4
```

### Kryteria sukcesu:
- ✅ Komputer otrzymał IP z zakresu 192.168.30.100-200
- ✅ Gateway: 192.168.30.1

---

## TEST 7: Ping do gateway (wewnątrz VLAN)

### Cel:
Sprawdzić komunikację z gateway w tym samym VLAN-ie.

### Kroki:
1. Z **Komputera A** (VLAN 10):
   ```bash
   ping 192.168.10.1
   ```

2. Z **Komputera B** (VLAN 20):
   ```bash
   ping 192.168.20.1
   ```

3. Z **Komputera C** (VLAN 30):
   ```bash
   ping 192.168.30.1
   ```

### Oczekiwany wynik:
```
Reply from 192.168.10.1: bytes=32 time<1ms TTL=64
Reply from 192.168.20.1: bytes=32 time<1ms TTL=64
Reply from 192.168.30.1: bytes=32 time<1ms TTL=64
```

### Kryteria sukcesu:
- ✅ Wszystkie pingi przechodzą (Reply)
- ✅ Czas odpowiedzi < 10ms

---

## TEST 8: Izolacja VLAN - Ping między VLAN 20 i VLAN 30 (powinien być zablokowany)

### Cel:
Sprawdzić, czy firewall blokuje komunikację między VLAN 20 i VLAN 30.

### Kroki:
1. Z **Komputera B** (VLAN 20) pinguj gateway VLAN 30:
   ```bash
   ping 192.168.30.1
   ```

2. Z **Komputera C** (VLAN 30) pinguj gateway VLAN 20:
   ```bash
   ping 192.168.20.1
   ```

### Oczekiwany wynik:
```
Request timed out.
Request timed out.
Request timed out.
```

### Kryteria sukcesu:
- ✅ Ping **nie** przechodzi (timeout)
- ✅ Firewall blokuje ruch między VLAN 20 ↔ VLAN 30

---

## TEST 9: VLAN 10 (Admin) ma dostęp do wszystkich VLAN

### Cel:
Sprawdzić, czy VLAN 10 może komunikować się z VLAN 20 i VLAN 30.

### Kroki:
1. Z **Komputera A** (VLAN 10) pinguj gateway VLAN 20:
   ```bash
   ping 192.168.20.1
   ```

2. Z **Komputera A** (VLAN 10) pinguj gateway VLAN 30:
   ```bash
   ping 192.168.30.1
   ```

### Oczekiwany wynik:
```
Reply from 192.168.20.1: bytes=32 time<1ms TTL=64
Reply from 192.168.30.1: bytes=32 time<1ms TTL=64
```

### Kryteria sukcesu:
- ✅ Oba pingi przechodzą (Reply)
- ✅ VLAN 10 ma pełny dostęp (brak blokad firewall)

---

## TEST 10: Dostęp do Internetu (NAT)

### Cel:
Sprawdzić, czy klienci w VLAN 20 i VLAN 30 mają dostęp do Internetu przez NAT.

### Kroki:
1. Z **Komputera B** (VLAN 20) pinguj serwer Google DNS:
   ```bash
   ping 8.8.8.8
   ```

2. Z **Komputera C** (VLAN 30) pinguj serwer Google DNS:
   ```bash
   ping 8.8.8.8
   ```

3. Otwórz przeglądarkę i wejdź na: **http://www.google.com**

### Oczekiwany wynik:
```
Reply from 8.8.8.8: bytes=32 time=20ms TTL=119
```

Przeglądarka: strona Google się ładuje ✅

### Kryteria sukcesu:
- ✅ Ping do 8.8.8.8 przechodzi
- ✅ Strony internetowe się ładują
- ✅ NAT działa poprawnie

---

## TEST 11: DHCP Client na WAN (ether1)

### Cel:
Sprawdzić, czy MikroTik otrzymał IP z DHCP na ether1.

### Kroki:
1. Wykonaj komendę:
   ```routeros
   /ip dhcp-client print detail
   ```

### Oczekiwany wynik:
```
 0   interface=ether1 
     status=bound 
     address=<IP_WAN>/XX 
     gateway=<GATEWAY_WAN> 
     dhcp-server=<DHCP_SERVER_WAN>
```

### Kryteria sukcesu:
- ✅ Status: **bound** (otrzymał IP)
- ✅ Address: poprawny IP z WAN
- ✅ Gateway: poprawny gateway

---

## TEST 12: Zarządzanie tylko z VLAN 10

### Cel:
Sprawdzić, czy dostęp do Winbox/WebFig jest ograniczony do VLAN 10.

### Kroki:
1. Z **Komputera A** (VLAN 10) otwórz Winbox:
   - Połącz się z: **192.168.10.1**

2. Z **Komputera B** (VLAN 20) otwórz Winbox:
   - Spróbuj połączyć się z: **192.168.20.1**

3. Z **Komputera C** (VLAN 30) otwórz Winbox:
   - Spróbuj połączyć się z: **192.168.30.1**

### Oczekiwany wynik:
- ✅ Komputer A (VLAN 10): Połączenie udane
- ❌ Komputer B (VLAN 20): Timeout / Connection refused
- ❌ Komputer C (VLAN 30): Timeout / Connection refused

### Kryteria sukcesu:
- ✅ Tylko VLAN 10 ma dostęp do zarządzania
- ✅ VLAN 20 i 30 nie mogą połączyć się z Winbox/WebFig

---

## TEST 13: Statystyki firewall

### Cel:
Sprawdzić, czy reguły firewall są aktywne i zliczają pakiety.

### Kroki:
1. Wykonaj komendę:
   ```routeros
   /ip firewall filter print stats
   ```

### Oczekiwany wynik:
```
 # CHAIN      ACTION  IN-INTERFACE  OUT-INTERFACE  PACKETS  BYTES
 0 forward    accept  ...           ...            XXXX     XXXXX
 1 forward    drop    vlan20        vlan30         XX       XXXX
 2 forward    drop    vlan30        vlan20         XX       XXXX
```

### Kryteria sukcesu:
- ✅ Reguły blokujące (drop) mają niezerową liczbę pakietów (oznacza, że działają)
- ✅ Reguły accept mają dużą liczbę pakietów (ruch przechodzi)

---

## Podsumowanie testów

### Checklist:

| Test | Opis | Status |
|------|------|--------|
| 1 | Interfejsy VLAN | ☐ |
| 2 | Adresy IP | ☐ |
| 3 | DHCP Server | ☐ |
| 4 | DHCP Client VLAN 10 | ☐ |
| 5 | DHCP Client VLAN 20 | ☐ |
| 6 | DHCP Client VLAN 30 | ☐ |
| 7 | Ping do gateway | ☐ |
| 8 | Izolacja VLAN 20 ↔ VLAN 30 | ☐ |
| 9 | VLAN 10 dostęp do wszystkich | ☐ |
| 10 | Dostęp do Internetu (NAT) | ☐ |
| 11 | DHCP Client WAN | ☐ |
| 12 | Zarządzanie tylko z VLAN 10 | ☐ |
| 13 | Statystyki firewall | ☐ |

### Ocena końcowa:

- **13/13 testów zaliczonych:** ✅ Konfiguracja pełna i poprawna (100%)
- **10-12 testów zaliczonych:** ⚠️ Konfiguracja prawie poprawna (80-90%)
- **< 10 testów zaliczonych:** ❌ Konfiguracja wymaga poprawek (< 80%)

---

**Czas wykonania testów:** ~30 minut  
**Autor:** Materiały dydaktyczne ZSZiP Krościenko  
**Data:** 2025-11-12
