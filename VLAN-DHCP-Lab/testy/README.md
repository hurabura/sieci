# Instrukcja instalacji i uruchomienia

## Instalacja bibliotek Python (dla skryptu walidacyjnego)

### Windows (PowerShell):

```powershell
# Upewnij się, że Python 3.7+ jest zainstalowany
python --version

# Zainstaluj wymagane biblioteki
pip install librouteros ping3
```

### Linux/macOS:

```bash
# Upewnij się, że Python 3.7+ jest zainstalowany
python3 --version

# Zainstaluj wymagane biblioteki
pip3 install librouteros ping3

# Ping3 wymaga uprawnień root (opcjonalnie)
sudo setcap cap_net_raw+ep $(which python3)
```

---

## Uruchomienie skryptu walidacyjnego

### Windows (PowerShell):

```powershell
cd E:\_git\sieci\VLAN-DHCP-Lab\testy

# Uruchom walidację (podmień hasło)
python validate.py --host 192.168.10.1 --user admin --password twoje_haslo
```

### Linux/macOS:

```bash
cd ~/sieci/VLAN-DHCP-Lab/testy

# Uruchom walidację
python3 validate.py --host 192.168.10.1 --user admin --password twoje_haslo
```

---

## Przykładowy wynik:

```
============================================================
🔍 WALIDATOR KONFIGURACJI VLAN I DHCP
============================================================
Host: 192.168.10.1
User: admin
============================================================
🔌 Łączenie z 192.168.10.1...
✅ Połączono

📝 Test 1: Interfejsy VLAN
  ✅ vlan10: VLAN ID 10
  ✅ vlan20: VLAN ID 20
  ✅ vlan30: VLAN ID 30

📝 Test 2: Adresy IP
  ✅ vlan10: 192.168.10.1/24
  ✅ vlan20: 192.168.20.1/24
  ✅ vlan30: 192.168.30.1/24

📝 Test 3: Serwery DHCP
  ✅ dhcp10: aktywny
  ✅ dhcp20: aktywny
  ✅ dhcp30: aktywny

📝 Test 4: DHCP Client (WAN)
  ✅ DHCP Client: aktywny (IP: 10.0.0.123/24)

📝 Test 5: NAT (masquerade)
  ✅ NAT (masquerade): skonfigurowany

📝 Test 6: Firewall (izolacja VLAN)
  ✅ Blokada VLAN 20 → VLAN 30
  ✅ Blokada VLAN 30 → VLAN 20

📝 Test 7: Ping do gateway VLAN
  ✅ VLAN 10 (192.168.10.1): 0.8 ms
  ✅ VLAN 20 (192.168.20.1): 1.2 ms
  ✅ VLAN 30 (192.168.30.1): 0.9 ms

============================================================
📊 PODSUMOWANIE TESTÓW
============================================================
✅ PASS     Interfejsy VLAN
✅ PASS     Adresy IP
✅ PASS     Serwery DHCP
✅ PASS     DHCP Client WAN
✅ PASS     NAT
✅ PASS     Firewall (izolacja)
✅ PASS     Ping do gateway
============================================================
Wynik: 7/7 testów zaliczonych (100%)
🎉 Konfiguracja pełna i poprawna!
```

---

## Backup konfiguracji

### Utworzenie backup na MikroTik:

```routeros
# Backup binarny
/system backup save name=vlan-dhcp-lab

# Eksport tekstowy
/export file=vlan-dhcp-lab
```

Pliki znajdziesz w **Files** (Winbox) lub `/` (terminal).

### Pobranie backup przez Winbox:

1. **Files** (menu po lewej)
2. Zaznacz plik: `vlan-dhcp-lab.backup` i `vlan-dhcp-lab.rsc`
3. Przeciągnij na pulpit (Drag & Drop)

### Przywrócenie backup:

```routeros
# Przywróć backup binarny
/system backup load name=vlan-dhcp-lab

# Importuj konfigurację tekstową
/import file-name=vlan-dhcp-lab.rsc
```

---

**Autor:** Materiały dydaktyczne ZSZiP Krościenko  
**Data:** 2025-11-12
