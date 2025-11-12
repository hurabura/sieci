# Instrukcja konfiguracji: D-Link DGS-1211-16P

## Cel
Skonfigurować VLAN 10, 20, 30 z portami trunk (port 1) i access (porty 2-5).

---

## Przed rozpoczęciem

### Reset do ustawień fabrycznych (opcjonalnie):
1. Zaloguj się do przełącznika: http://192.168.0.1
2. **Username:** admin
3. **Password:** (puste lub "admin")
4. **Tools → Reset → Factory Default**
5. Poczekaj 2 minuty na restart

### Dostęp do GUI:
- Podłącz komputer do dowolnego portu (1-16)
- Ustaw IP komputera: **192.168.0.100/24** (statyczny)
- Przeglądarka: **http://192.168.0.1**
- Login: **admin** / hasło: (puste)

---

## Krok 1: Utworzenie VLAN

### 1.1 Przejdź do konfiguracji VLAN
**Menu: L2 Features → VLAN → 802.1Q VLAN**

### 1.2 Utwórz VLAN 10 (Admin)
1. Kliknij **Create VLAN**
2. Wypełnij pola:
   - **VLAN ID:** `10`
   - **VLAN Name:** `Admin`
3. **Tagged Ports:** Zaznacz **Port 1** (checkbox lub lista)
4. **Untagged Ports:** Zaznacz **Port 2** i **Port 5**
5. Kliknij **Apply**

**Efekt:**
- Port 1: tagged VLAN 10 (trunk)
- Port 2: untagged VLAN 10 (access dla administracji)
- Port 5: untagged VLAN 10 (access dla administracji)

### 1.3 Utwórz VLAN 20 (Users)
1. Kliknij **Create VLAN**
2. Wypełnij pola:
   - **VLAN ID:** `20`
   - **VLAN Name:** `Users`
3. **Tagged Ports:** Zaznacz **Port 1**
4. **Untagged Ports:** Zaznacz **Port 3**
5. Kliknij **Apply**

**Efekt:**
- Port 1: tagged VLAN 20 (trunk)
- Port 3: untagged VLAN 20 (access dla użytkowników)

### 1.4 Utwórz VLAN 30 (Guests)
1. Kliknij **Create VLAN**
2. Wypełnij pola:
   - **VLAN ID:** `30`
   - **VLAN Name:** `Guests`
3. **Tagged Ports:** Zaznacz **Port 1**
4. **Untagged Ports:** Zaznacz **Port 4**
5. Kliknij **Apply**

**Efekt:**
- Port 1: tagged VLAN 30 (trunk)
- Port 4: untagged VLAN 30 (access dla gości)

### 1.5 Weryfikacja
**Menu: L2 Features → VLAN → 802.1Q VLAN → VLAN List**

Powinieneś zobaczyć tabelę:

| VLAN ID | VLAN Name | Tagged Ports | Untagged Ports |
|---------|-----------|--------------|----------------|
| 1 | Default | - | (pozostałe porty) |
| 10 | Admin | 1 | 2, 5 |
| 20 | Users | 1 | 3 |
| 30 | Guests | 1 | 4 |

---

## Krok 2: Ustawienie PVID portów

### 2.1 Przejdź do konfiguracji PVID
**Menu: L2 Features → VLAN → 802.1Q PVID Setting**

### 2.2 Ustaw PVID dla portów access

Wypełnij tabelę PVID:

| Port | PVID | Komentarz |
|------|------|-----------|
| 1 | 1 | Trunk (domyślnie 1, nie zmieniane) |
| 2 | 10 | Access VLAN 10 (Admin) |
| 3 | 20 | Access VLAN 20 (Users) |
| 4 | 30 | Access VLAN 30 (Guests) |
| 5 | 10 | Access VLAN 10 (Admin) |
| 6-16 | 1 | Nieużywane (domyślnie) |

**Jak ustawić:**
1. Zaznacz port (np. Port 2)
2. W polu **PVID** wpisz: `10`
3. Kliknij **Apply**
4. Powtórz dla portów 3, 4, 5

### 2.3 Weryfikacja
**Menu: L2 Features → VLAN → 802.1Q PVID Setting**

Sprawdź, czy PVID jest poprawnie ustawiony dla portów 2, 3, 4, 5.

---

## Krok 3: Włączenie Ingress Filtering (opcjonalnie, zwiększa bezpieczeństwo)

### 3.1 Przejdź do zaawansowanych ustawień VLAN
**Menu: L2 Features → VLAN → 802.1Q Advanced**

### 3.2 Włącz Ingress Checking
1. **Ingress Checking:** Zaznacz **Enable**
2. Zastosuj dla **All Ports** lub wybierz porty 1-5
3. Kliknij **Apply**

**Efekt:**
- Ramki z tagiem VLAN, który nie jest zdefiniowany na porcie, będą odrzucane.
- Zwiększa bezpieczeństwo (zapobiega VLAN hopping).

---

## Krok 4: Ustawienie typu ramek (Frame Types)

### 4.1 Konfiguracja portów trunk i access
**Menu: L2 Features → VLAN → 802.1Q Advanced → Port Settings**

| Port | Frame Type | Komentarz |
|------|------------|-----------|
| 1 | **Admit All** lub **Admit Tagged Only** | Trunk (przyjmuje tagowane) |
| 2 | **Admit Untagged Only** | Access VLAN 10 |
| 3 | **Admit Untagged Only** | Access VLAN 20 |
| 4 | **Admit Untagged Only** | Access VLAN 30 |
| 5 | **Admit Untagged Only** | Access VLAN 10 |

**Jak ustawić:**
1. Wybierz port (np. Port 2)
2. **Acceptable Frame Type:** wybierz **Admit Untagged Only**
3. Kliknij **Apply**
4. Powtórz dla portów 3, 4, 5

**Port 1 (trunk):**
- **Acceptable Frame Type:** **Admit All** (lub **Admit Tagged Only** dla większego bezpieczeństwa)

---

## Krok 5: Zapisanie konfiguracji

### 5.1 Zapisz konfigurację w pamięci nieulotnej
**Menu: Save → Configuration**

1. Kliknij **Save Configuration**
2. Potwierdź: **OK**

**⚠️ WAŻNE:** Bez zapisania konfiguracji zmiany zostaną utracone po restarcie!

### 5.2 Backup konfiguracji (opcjonalnie)
**Menu: Tools → Backup/Restore**

1. Kliknij **Backup Configuration**
2. Zapisz plik: `dlink-dgs1211-vlan-config.cfg`
3. Przechowaj w bezpiecznym miejscu

---

## Krok 6: Weryfikacja konfiguracji

### 6.1 Sprawdź VLAN Table
**Menu: L2 Features → VLAN → 802.1Q VLAN → VLAN List**

Powinna wyglądać tak:

```
VLAN ID | Name    | Tagged Ports | Untagged Ports
--------|---------|--------------|---------------
10      | Admin   | 1            | 2, 5
20      | Users   | 1            | 3
30      | Guests  | 1            | 4
```

### 6.2 Sprawdź PVID portów
**Menu: L2 Features → VLAN → 802.1Q PVID Setting**

```
Port | PVID
-----|-----
1    | 1
2    | 10
3    | 20
4    | 30
5    | 10
```

### 6.3 Sprawdź MAC Address Table
**Menu: L2 Features → FDB → MAC Address Table**

Po podłączeniu komputerów powinieneś zobaczyć adresy MAC przypisane do odpowiednich VLAN.

---

## Test konfiguracji

### Test 1: Podłącz komputer do portu 2 (VLAN 10)
1. Ustaw IP komputera na DHCP (automatyczny)
2. Sprawdź, czy komputer otrzymał IP z zakresu: **192.168.10.100-200**
3. Ping do gateway: `ping 192.168.10.1`
   - **Oczekiwany wynik:** ✅ Reply

### Test 2: Podłącz komputer do portu 3 (VLAN 20)
1. Ustaw IP komputera na DHCP
2. Sprawdź, czy komputer otrzymał IP z zakresu: **192.168.20.100-200**
3. Ping do gateway: `ping 192.168.20.1`
   - **Oczekiwany wynik:** ✅ Reply

### Test 3: Podłącz komputer do portu 4 (VLAN 30)
1. Ustaw IP komputera na DHCP
2. Sprawdź, czy komputer otrzymał IP z zakresu: **192.168.30.100-200**
3. Ping do gateway: `ping 192.168.30.1`
   - **Oczekiwany wynik:** ✅ Reply

### Test 4: Trunk (port 1)
1. Podłącz do portu 1 urządzenie wysyłające tagowane ramki (np. TP-Link)
2. Sprawdź, czy VLAN 10, 20, 30 są przełączane między przełącznikami

---

## Troubleshooting

### Problem: Komputer nie otrzymuje IP z DHCP

**Przyczyny:**
1. PVID portu jest błędny
2. VLAN nie jest utworzony poprawnie
3. DHCP Server na MikroTik nie działa

**Rozwiązanie:**
1. Sprawdź PVID: **L2 Features → VLAN → 802.1Q PVID Setting**
2. Sprawdź VLAN: **L2 Features → VLAN → 802.1Q VLAN → VLAN List**
3. Sprawdź DHCP na MikroTik: `/ip dhcp-server print`

### Problem: Port trunk nie przekazuje VLAN

**Przyczyny:**
1. Port 1 nie ma tagged VLAN 10, 20, 30
2. Ingress Filtering blokuje ramki

**Rozwiązanie:**
1. Sprawdź: **L2 Features → VLAN → 802.1Q VLAN → VLAN List** → Port 1 powinien być w kolumnie **Tagged**
2. Wyłącz Ingress Filtering tymczasowo: **L2 Features → VLAN → 802.1Q Advanced → Ingress Checking → Disable**

### Problem: VLAN hopping (urządzenie w VLAN 20 widzi VLAN 30)

**Przyczyny:**
1. Brak Ingress Filtering
2. Źle skonfigurowane Frame Types

**Rozwiązanie:**
1. Włącz Ingress Filtering: **L2 Features → VLAN → 802.1Q Advanced → Ingress Checking → Enable**
2. Ustaw Frame Types: **Admit Untagged Only** dla portów access

---

## Podsumowanie

✅ **Wykonane kroki:**
- [ ] Utworzenie VLAN 10, 20, 30
- [ ] Konfiguracja portu trunk (port 1)
- [ ] Konfiguracja portów access (port 2, 3, 4, 5)
- [ ] Ustawienie PVID
- [ ] Włączenie Ingress Filtering
- [ ] Zapisanie konfiguracji
- [ ] Backup konfiguracji
- [ ] Testy weryfikacyjne

**Następny krok:** Przejdź do konfiguracji TP-Link T1500G-10PS (`02-tplink-t1500g-10ps.md`)

---

## Screenshoty (przykładowe)

### VLAN List:
```
┌─────────────────────────────────────────────┐
│ VLAN Configuration                          │
├─────────┬─────────┬──────────┬─────────────┤
│ VLAN ID │ Name    │ Tagged   │ Untagged    │
├─────────┼─────────┼──────────┼─────────────┤
│ 10      │ Admin   │ 1        │ 2, 5        │
│ 20      │ Users   │ 1        │ 3           │
│ 30      │ Guests  │ 1        │ 4           │
└─────────┴─────────┴──────────┴─────────────┘
```

### PVID Configuration:
```
┌─────────────────────────┐
│ Port PVID Configuration │
├──────┬──────────────────┤
│ Port │ PVID             │
├──────┼──────────────────┤
│ 1    │ 1 (Trunk)        │
│ 2    │ 10 (Admin)       │
│ 3    │ 20 (Users)       │
│ 4    │ 30 (Guests)      │
│ 5    │ 10 (Admin)       │
└──────┴──────────────────┘
```

---

**Czas wykonania:** ~15 minut  
**Poziom trudności:** ⭐⭐⭐☆☆ (średni)

---

**Autor:** Materiały dydaktyczne ZSZiP Krościenko  
**Data:** 2025-11-12  
**Wersja:** 1.0
