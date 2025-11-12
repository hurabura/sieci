# Laboratorium: Konfiguracja VLAN i DHCP Server

## Opis zadania

Zadanie polega na skonfigurowaniu segmentacji sieci przy użyciu VLAN-ów na przełącznikach **D-Link DGS-1211-16P** i **TP-Link T1500G-10PS** oraz routerze **MikroTik hAP lite** z RouterOS 6.49.

Studenci nauczą się:
- Tworzyć i zarządzać VLAN-ami 802.1Q
- Konfigurować porty trunk i access
- Ustawiać PVID i ingress filtering
- Konfigurować serwery DHCP dla wielu podsieci
- Konfigurować klienta DHCP na routerze (WAN)
- Izolować ruch między VLAN-ami za pomocą firewall
- Weryfikować poprawność konfiguracji

---

## Topologia sieci

```
         Internet (WAN)
              |
              | (DHCP Client)
              |
    ┌─────────▼──────────┐
    │  MikroTik hAP lite │  Router + DHCP Server
    │   RouterOS 6.49    │  192.168.10.1/24 (VLAN 10)
    │                    │  192.168.20.1/24 (VLAN 20)
    │    ether1: WAN     │  192.168.30.1/24 (VLAN 30)
    │    ether2: TRUNK   │
    └─────────┬──────────┘
              | Tagged: VLAN 10, 20, 30
              |
    ┌─────────▼──────────┐
    │ TP-Link T1500G-10PS│  Przełącznik zarządzalny L2
    │   Port 1: TRUNK    │
    │   Port 2: TRUNK    │  Przekazuje VLAN między urządzeniami
    └─────────┬──────────┘
              | Tagged: VLAN 10, 20, 30
              |
    ┌─────────▼──────────┐
    │ D-Link DGS-1211-16P│  Przełącznik zarządzalny L2
    │   Port 1: TRUNK    │  Tagged: VLAN 10, 20, 30
    │   Port 2: ACCESS   │  VLAN 10 (Admin) PVID=10
    │   Port 3: ACCESS   │  VLAN 20 (Users) PVID=20
    │   Port 4: ACCESS   │  VLAN 30 (Guests) PVID=30
    │   Port 5: ACCESS   │  VLAN 10 (Admin) PVID=10
    └────────────────────┘
              |
         ┌────┴────┬─────┬─────┐
         │         │     │     │
      Komputer  Komputer Komputer Komputer
      (Admin)   (User)  (Guest)  (Admin)
    VLAN 10   VLAN 20  VLAN 30  VLAN 10
```

---

## Specyfikacja VLAN

| VLAN ID | Nazwa | Podsieć | Gateway | Przeznaczenie | Porty Access (D-Link) |
|---------|-------|---------|---------|---------------|------------------------|
| **10** | Admin | 192.168.10.0/24 | 192.168.10.1 | Administracja, zarządzanie | Port 2, 5 |
| **20** | Users | 192.168.20.0/24 | 192.168.20.1 | Użytkownicy końcowi | Port 3 |
| **30** | Guests | 192.168.30.0/24 | 192.168.30.1 | Goście (izolacja) | Port 4 |

### Pule DHCP:

| VLAN | Zakres IP | DNS |
|------|-----------|-----|
| 10 | 192.168.10.100 - 192.168.10.200 | 8.8.8.8, 8.8.4.4 |
| 20 | 192.168.20.100 - 192.168.20.200 | 8.8.8.8, 8.8.4.4 |
| 30 | 192.168.30.100 - 192.168.30.200 | 8.8.8.8, 8.8.4.4 |

---

## Wymagania sprzętowe

### Przełączniki:
- **D-Link DGS-1211-16P** (16 portów Gigabit PoE)
  - Firmware: najnowszy
  - Dostęp: GUI (http://192.168.0.1)
  
- **TP-Link T1500G-10PS** (8 portów Gigabit PoE + 2 SFP)
  - Firmware: najnowszy
  - Dostęp: GUI (http://192.168.0.1)

### Router:
- **MikroTik hAP lite** (RB941-2nD)
  - RouterOS wersja **6.49** (ważne: nie v7!)
  - Dostęp: Winbox lub Terminal

### Komputery testowe:
- Minimum 3 komputery z kartami sieciowymi Ethernet
- System operacyjny: Windows/Linux
- Oprogramowanie: Wireshark (opcjonalnie)

### Kable:
- 5x kabli Ethernet Cat5e/Cat6

---

## Struktura katalogów projektu

```
VLAN-DHCP-Lab/
├── README.md                          # Ten plik
├── topologia/
│   └── diagram.txt                    # Schemat ASCII topologii
├── konfiguracje/
│   ├── 01-dlink-dgs1211-16p.md       # Instrukcja D-Link
│   ├── 02-tplink-t1500g-10ps.md      # Instrukcja TP-Link
│   ├── 03-mikrotik-hap-lite.rsc      # Skrypt RouterOS
│   ├── 03-mikrotik-hap-lite.md       # Instrukcja MikroTik
│   └── backup/                        # Backup konfiguracji
│       ├── dlink-config.cfg
│       ├── tplink-config.cfg
│       └── mikrotik-config.backup
├── testy/
│   ├── test-plan.md                   # Plan testów
│   ├── validate.py                    # Skrypt walidacyjny Python
│   └── troubleshooting.md             # Rozwiązywanie problemów
└── materialy/
    ├── screenshots/                   # Zrzuty ekranu GUI
    └── packet-tracer/                 # Symulacja (opcjonalnie)
        └── vlan-dhcp-lab.pkt
```

---

## Przebieg zajęć (90 minut)

### Część 1: Wprowadzenie teoretyczne (15 min)
- Omówienie VLAN 802.1Q (tagged/untagged)
- Porty trunk vs access
- PVID i ingress filtering
- Serwer DHCP i klient DHCP

### Część 2: Konfiguracja przełączników (30 min)
1. **D-Link DGS-1211-16P** (15 min)
   - Utworzenie VLAN 10, 20, 30
   - Konfiguracja portów trunk i access
   - Ustawienie PVID
   
2. **TP-Link T1500G-10PS** (15 min)
   - Utworzenie VLAN 10, 20, 30
   - Konfiguracja portów trunk

### Część 3: Konfiguracja MikroTik (30 min)
1. Utworzenie interfejsów VLAN
2. Przypisanie adresów IP
3. Konfiguracja DHCP Server (3 serwery)
4. Konfiguracja DHCP Client (WAN)
5. NAT i firewall

### Część 4: Testy i weryfikacja (15 min)
1. Sprawdzenie przydzielania adresów IP
2. Test komunikacji wewnątrz VLAN
3. Test izolacji między VLAN-ami
4. Test dostępu do Internetu

---

## Kryteria oceny

| Kryterium | Punkty | Opis |
|-----------|--------|------|
| **VLAN na D-Link** | 15 | Poprawne utworzenie VLAN 10, 20, 30 + porty trunk/access |
| **VLAN na TP-Link** | 10 | Poprawne utworzenie VLAN 10, 20, 30 + porty trunk |
| **Interfejsy VLAN (MikroTik)** | 10 | 3 interfejsy VLAN z prawidłowymi ID i adresami IP |
| **DHCP Server** | 20 | 3 serwery DHCP działające poprawnie, klienci otrzymują IP |
| **DHCP Client** | 10 | MikroTik otrzymuje IP z WAN |
| **NAT** | 10 | Klienci w VLAN 20/30 mają dostęp do Internetu |
| **Firewall (izolacja)** | 10 | VLAN 20 i 30 nie komunikują się ze sobą |
| **Dokumentacja** | 10 | Wypełniony arkusz testowy + backup konfiguracji |
| **Troubleshooting** | 5 | Samodzielne rozwiązanie problemów |
| **SUMA** | **100** | |

---

## Rozpoczęcie pracy

### Krok 1: Przygotowanie środowiska
```bash
# Sklonuj repozytorium
git clone <adres-repo>
cd VLAN-DHCP-Lab

# Sprawdź strukturę
ls -la
```

### Krok 2: Przeczytaj instrukcje
- `konfiguracje/01-dlink-dgs1211-16p.md`
- `konfiguracje/02-tplink-t1500g-10ps.md`
- `konfiguracje/03-mikrotik-hap-lite.md`

### Krok 3: Wykonaj konfigurację krok po kroku

### Krok 4: Uruchom testy
```bash
cd testy
python validate.py
```

---

## Uwagi i wskazówki

⚠️ **Przed rozpoczęciem:**
- Zresetuj wszystkie urządzenia do ustawień fabrycznych
- Zapisz backup przed każdą zmianą
- Używaj Safe Mode w MikroTik (Ctrl+X)
- Dokumentuj każdy krok

💡 **Dobre praktyki:**
- Zawsze konfiguruj najpierw porty trunk, potem access
- Sprawdzaj PVID po każdej zmianie
- Testuj po skonfigurowaniu każdego urządzenia
- Używaj Wireshark do analizy ruchu VLAN

🔧 **W razie problemów:**
- Sprawdź `testy/troubleshooting.md`
- Zweryfikuj logi DHCP na MikroTik: `/log print`
- Sprawdź tabelę MAC na przełącznikach
- Użyj `ping` i `traceroute` do diagnozowania

---

## Zasoby dodatkowe

### Dokumentacja producenta:
- [D-Link DGS-1211 User Manual](https://www.dlink.com/)
- [TP-Link T1500G User Guide](https://www.tp-link.com/)
- [MikroTik Wiki - VLAN](https://wiki.mikrotik.com/wiki/Manual:Interface/VLAN)
- [MikroTik Wiki - DHCP](https://wiki.mikrotik.com/wiki/Manual:IP/DHCP_Server)

### Tutoriale video:
- YouTube: "MikroTik VLAN Configuration"
- YouTube: "802.1Q VLAN Tutorial"

---

## Kontakt i wsparcie

**Prowadzący:** [Imię i nazwisko]  
**Email:** [email]  
**Konsultacje:** [godziny]

**GitHub Issues:** Zgłaszaj problemy przez zakładkę Issues w repozytorium

---

## Licencja

Materiały dydaktyczne dla **Zespół Szkół Zawodowych i Policealnych w Krościenku nad Dunajcem**

© 2025 ZSZiP Krościenko nad Dunajcem
