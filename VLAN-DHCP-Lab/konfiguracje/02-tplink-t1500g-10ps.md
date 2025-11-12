# Instrukcja konfiguracji: TP-Link T1500G-10PS

## Cel
Skonfigurować VLAN 10, 20, 30 z portami trunk (port 1 do D-Link, port 2 do MikroTik).

---

## Przed rozpoczęciem

### Reset do ustawień fabrycznych (opcjonalnie):
1. Zaloguj się do przełącznika: http://192.168.0.1
2. **Username:** admin
3. **Password:** admin
4. **System Tools → Factory Defaults → Restore**
5. Poczekaj 2 minuty na restart

### Dostęp do GUI:
- Podłącz komputer do dowolnego portu
- Ustaw IP komputera: **192.168.0.100/24** (statyczny)
- Przeglądarka: **http://192.168.0.1**
- Login: **admin** / hasło: **admin**

---

## Krok 1: Utworzenie VLAN

### 1.1 Przejdź do konfiguracji VLAN
**Menu: VLAN → 802.1Q VLAN → VLAN Config**

### 1.2 Utwórz VLAN 10 (Admin)
1. **VLAN ID:** wpisz `10`
2. **VLAN Name:** wpisz `Admin`
3. Kliknij **Create**

**Konfiguracja portów dla VLAN 10:**
1. Znajdź wiersz z **VLAN 10**
2. Dla **Port 1** i **Port 2** ustaw: **Tagged**
3. Pozostałe porty: **Not Member**
4. Kliknij **Apply**

**Efekt:**
- Port 1: tagged VLAN 10 (trunk do D-Link)
- Port 2: tagged VLAN 10 (trunk do MikroTik)

### 1.3 Utwórz VLAN 20 (Users)
1. **VLAN ID:** wpisz `20`
2. **VLAN Name:** wpisz `Users`
3. Kliknij **Create**

**Konfiguracja portów dla VLAN 20:**
1. Znajdź wiersz z **VLAN 20**
2. Dla **Port 1** i **Port 2** ustaw: **Tagged**
3. Pozostałe porty: **Not Member**
4. Kliknij **Apply**

**Efekt:**
- Port 1: tagged VLAN 20 (trunk do D-Link)
- Port 2: tagged VLAN 20 (trunk do MikroTik)

### 1.4 Utwórz VLAN 30 (Guests)
1. **VLAN ID:** wpisz `30`
2. **VLAN Name:** wpisz `Guests`
3. Kliknij **Create**

**Konfiguracja portów dla VLAN 30:**
1. Znajdź wiersz z **VLAN 30**
2. Dla **Port 1** i **Port 2** ustaw: **Tagged**
3. Pozostałe porty: **Not Member**
4. Kliknij **Apply**

**Efekt:**
- Port 1: tagged VLAN 30 (trunk do D-Link)
- Port 2: tagged VLAN 30 (trunk do MikroTik)

### 1.5 Weryfikacja
**Menu: VLAN → 802.1Q VLAN → VLAN Config**

Powinieneś zobaczyć tabelę:

| VLAN ID | VLAN Name | Port 1 | Port 2 | Port 3-10 |
|---------|-----------|--------|--------|-----------|
| 1 | Default | Untagged | Untagged | Untagged |
| 10 | Admin | Tagged | Tagged | Not Member |
| 20 | Users | Tagged | Tagged | Not Member |
| 30 | Guests | Tagged | Tagged | Not Member |

---

## Krok 2: Ustawienie PVID portów

### 2.1 Przejdź do konfiguracji PVID
**Menu: VLAN → 802.1Q VLAN → Port Config**

### 2.2 Ustaw PVID dla portów trunk

| Port | PVID | Komentarz |
|------|------|-----------|
| 1 | 1 | Trunk do D-Link (domyślnie 1) |
| 2 | 1 | Trunk do MikroTik (domyślnie 1) |
| 3-10 | 1 | Nieużywane |

**Jak ustawić:**
1. Znajdź wiersz z **Port 1**
2. **PVID:** pozostaw `1` (dla trunk domyślnie 1)
3. Kliknij **Apply**

**⚠️ UWAGA:** Dla portów trunk zazwyczaj PVID = 1 (native VLAN). Nie zmieniamy, chyba że mamy specyficzne wymagania.

### 2.3 Włącz Ingress Filtering
**Menu: VLAN → 802.1Q VLAN → Port Config**

| Port | Ingress Filtering |
|------|-------------------|
| 1 | **Enable** |
| 2 | **Enable** |

**Jak ustawić:**
1. Znajdź kolumnę **Ingress Filtering**
2. Dla **Port 1** i **Port 2** zaznacz **Enable**
3. Kliknij **Apply**

**Efekt:**
- Ramki z tagiem VLAN, który nie jest zdefiniowany na porcie, będą odrzucane.

---

## Krok 3: Ustawienie typu ramek (Frame Types)

### 3.1 Konfiguracja portów trunk
**Menu: VLAN → 802.1Q VLAN → Port Config**

| Port | Acceptable Frame Type | Komentarz |
|------|-----------------------|-----------|
| 1 | **Admit All** lub **Tag Only** | Trunk do D-Link |
| 2 | **Admit All** lub **Tag Only** | Trunk do MikroTik |

**Jak ustawić:**
1. Znajdź kolumnę **Acceptable Frame Type**
2. Dla **Port 1** wybierz: **Tag Only** (tylko tagowane ramki)
3. Dla **Port 2** wybierz: **Tag Only**
4. Kliknij **Apply**

**⚠️ UWAGA:**
- **Tag Only** = najbezpieczniejsze (tylko ramki z tagiem VLAN)
- **Admit All** = przyjmuje tagowane i untagged (mniej bezpieczne)

---

## Krok 4: Konfiguracja LAG (Link Aggregation) - opcjonalnie

Jeśli chcesz zwiększyć przepustowość między przełącznikami, możesz skonfigurować LAG (agregację łączy).

**Menu: Switching → LAG → LAG Config**

**Pomiń ten krok, jeśli nie używasz LAG.**

---

## Krok 5: Zapisanie konfiguracji

### 5.1 Zapisz konfigurację
**Menu: System Tools → Config → Save Config**

1. Kliknij **Save**
2. Potwierdź: **OK**

**⚠️ WAŻNE:** Bez zapisania konfiguracji zmiany zostaną utracone po restarcie!

### 5.2 Backup konfiguracji (opcjonalnie)
**Menu: System Tools → Config → Backup & Restore**

1. Sekcja **Backup Configuration**
2. Kliknij **Backup**
3. Zapisz plik: `tplink-t1500g-vlan-config.cfg`
4. Przechowuj w bezpiecznym miejscu

---

## Krok 6: Weryfikacja konfiguracji

### 6.1 Sprawdź VLAN Table
**Menu: VLAN → 802.1Q VLAN → VLAN Config**

Powinna wyglądać tak:

```
VLAN ID | Name    | Port 1 (Tagged) | Port 2 (Tagged)
--------|---------|-----------------|----------------
10      | Admin   | ✓               | ✓
20      | Users   | ✓               | ✓
30      | Guests  | ✓               | ✓
```

### 6.2 Sprawdź PVID portów
**Menu: VLAN → 802.1Q VLAN → Port Config**

```
Port | PVID | Ingress Filtering | Frame Type
-----|------|-------------------|------------
1    | 1    | Enable            | Tag Only
2    | 1    | Enable            | Tag Only
```

### 6.3 Sprawdź MAC Address Table
**Menu: Switching → MAC Address Table → Static MAC Config**

Po podłączeniu urządzeń powinieneś zobaczyć adresy MAC w odpowiednich VLAN-ach.

---

## Test konfiguracji

### Test 1: Połączenie D-Link ↔ TP-Link (Port 1)
1. Podłącz kabel Ethernet z **D-Link port 1** do **TP-Link port 1**
2. Sprawdź status portu:
   - **Menu: Switching → Port → Port Config**
   - Port 1 powinien być: **Link Up** (zielony)

### Test 2: Połączenie TP-Link ↔ MikroTik (Port 2)
1. Podłącz kabel Ethernet z **TP-Link port 2** do **MikroTik ether2**
2. Sprawdź status portu:
   - **Menu: Switching → Port → Port Config**
   - Port 2 powinien być: **Link Up** (zielony)

### Test 3: Przepływ VLAN przez trunk
1. Podłącz komputer do **D-Link port 2** (VLAN 10)
2. Sprawdź, czy komputer otrzymuje IP z DHCP: **192.168.10.x**
3. Ping do gateway: `ping 192.168.10.1`
   - **Oczekiwany wynik:** ✅ Reply (routing przez MikroTik)

---

## Troubleshooting

### Problem: Port 1 lub 2 ma status "Link Down"

**Przyczyny:**
1. Kabel nie jest podłączony
2. Kabel jest uszkodzony
3. Prędkość/duplex nie pasują

**Rozwiązanie:**
1. Sprawdź połączenia kabli
2. Wymień kabel
3. Ustaw **Auto Negotiation**: **Menu → Switching → Port → Port Config → Auto**

### Problem: VLAN nie są przełączane przez trunk

**Przyczyny:**
1. VLAN nie są skonfigurowane jako **Tagged** na portach 1 i 2
2. Ingress Filtering blokuje ramki
3. Frame Type = Tag Only blokuje untagged ramki

**Rozwiązanie:**
1. Sprawdź: **VLAN → 802.1Q VLAN → VLAN Config** → Port 1 i 2 powinny być **Tagged** dla VLAN 10, 20, 30
2. Wyłącz Ingress Filtering tymczasowo: **VLAN → Port Config → Ingress Filtering → Disable**
3. Zmień Frame Type na **Admit All** tymczasowo

### Problem: Brak dostępu do GUI po zmianie VLAN

**Przyczyny:**
1. Komputer jest w innym VLAN niż Management VLAN (domyślnie VLAN 1)
2. IP komputera nie jest w sieci 192.168.0.x

**Rozwiązanie:**
1. Podłącz komputer do portu, który jest **Untagged VLAN 1** (np. port 3-10)
2. Ustaw IP komputera: **192.168.0.100/24**
3. Przeglądarka: **http://192.168.0.1**

---

## Konfiguracja Management VLAN (opcjonalnie)

Jeśli chcesz zarządzać przełącznikiem przez dedykowany VLAN (np. VLAN 10), wykonaj:

### Krok 1: Utwórz interfejs VLAN dla zarządzania
**Menu: Network → Management VLAN**

1. **Management VLAN ID:** wpisz `10`
2. **IP Address:** wpisz `192.168.10.2`
3. **Subnet Mask:** `255.255.255.0`
4. **Gateway:** `192.168.10.1`
5. Kliknij **Apply**

### Krok 2: Połącz się przez nowy IP
- Przeglądarka: **http://192.168.10.2**
- Login: **admin** / hasło: **admin**

**⚠️ UWAGA:** Stracisz dostęp przez stary IP (192.168.0.1)!

---

## Podsumowanie

✅ **Wykonane kroki:**
- [ ] Utworzenie VLAN 10, 20, 30
- [ ] Konfiguracja portów trunk (port 1, 2)
- [ ] Ustawienie PVID (domyślnie 1 dla trunk)
- [ ] Włączenie Ingress Filtering
- [ ] Ustawienie Frame Type (Tag Only)
- [ ] Zapisanie konfiguracji
- [ ] Backup konfiguracji
- [ ] Testy weryfikacyjne

**Następny krok:** Przejdź do konfiguracji MikroTik hAP lite (`03-mikrotik-hap-lite.md`)

---

## Screenshoty (przykładowe)

### VLAN Config:
```
┌──────────────────────────────────────────────────┐
│ 802.1Q VLAN Configuration                        │
├─────────┬─────────┬─────────┬─────────┬─────────┤
│ VLAN ID │ Name    │ Port 1  │ Port 2  │ Port 3-10│
├─────────┼─────────┼─────────┼─────────┼─────────┤
│ 10      │ Admin   │ Tagged  │ Tagged  │ Not Mbr │
│ 20      │ Users   │ Tagged  │ Tagged  │ Not Mbr │
│ 30      │ Guests  │ Tagged  │ Tagged  │ Not Mbr │
└─────────┴─────────┴─────────┴─────────┴─────────┘
```

### Port Config:
```
┌────────────────────────────────────────────────┐
│ Port Configuration                             │
├──────┬──────┬───────────┬────────────────────┤
│ Port │ PVID │ Ingr Filt │ Frame Type         │
├──────┼──────┼───────────┼────────────────────┤
│ 1    │ 1    │ Enable    │ Tag Only           │
│ 2    │ 1    │ Enable    │ Tag Only           │
└──────┴──────┴───────────┴────────────────────┘
```

---

**Czas wykonania:** ~15 minut  
**Poziom trudności:** ⭐⭐⭐☆☆ (średni)

---

**Autor:** Materiały dydaktyczne ZSZiP Krościenko  
**Data:** 2025-11-12  
**Wersja:** 1.0
