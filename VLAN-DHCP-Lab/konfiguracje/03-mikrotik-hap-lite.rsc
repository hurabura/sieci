# Konfiguracja MikroTik hAP lite - RouterOS 6.49
# VLAN 10, 20, 30 + DHCP Server + DHCP Client (WAN)
# Data: 2025-11-12

# =====================================================
# CZĘŚĆ 1: PRZYGOTOWANIE
# =====================================================

# Reset do ustawień fabrycznych (opcjonalnie)
# UWAGA: To skasuje CAŁĄ konfigurację!
# /system reset-configuration no-defaults=yes skip-backup=yes

# Backup obecnej konfiguracji przed zmianami
/system backup save name=before-vlan-config

# Eksport konfiguracji tekstowej
/export file=before-vlan-config

# =====================================================
# CZĘŚĆ 2: UTWORZENIE INTERFEJSÓW VLAN
# =====================================================

# VLAN 10 - Administracja (na ether2 - trunk do TP-Link)
/interface vlan
add name=vlan10 vlan-id=10 interface=ether2 comment="VLAN 10 - Admin"

# VLAN 20 - Użytkownicy
add name=vlan20 vlan-id=20 interface=ether2 comment="VLAN 20 - Users"

# VLAN 30 - Goście
add name=vlan30 vlan-id=30 interface=ether2 comment="VLAN 30 - Guests"

# Weryfikacja utworzonych VLAN
/interface vlan print

# =====================================================
# CZĘŚĆ 3: PRZYPISANIE ADRESÓW IP
# =====================================================

# Gateway dla VLAN 10 (Admin)
/ip address
add address=192.168.10.1/24 interface=vlan10 comment="VLAN 10 Gateway"

# Gateway dla VLAN 20 (Users)
add address=192.168.20.1/24 interface=vlan20 comment="VLAN 20 Gateway"

# Gateway dla VLAN 30 (Guests)
add address=192.168.30.1/24 interface=vlan30 comment="VLAN 30 Gateway"

# Weryfikacja adresów IP
/ip address print

# =====================================================
# CZĘŚĆ 4: KONFIGURACJA DHCP SERVER - VLAN 10 (Admin)
# =====================================================

# Pula adresów IP dla VLAN 10
/ip pool
add name=pool10 ranges=192.168.10.100-192.168.10.200 comment="DHCP Pool VLAN 10"

# Serwer DHCP dla VLAN 10
/ip dhcp-server
add name=dhcp10 interface=vlan10 address-pool=pool10 disabled=no lease-time=1h

# Sieć DHCP dla VLAN 10
/ip dhcp-server network
add address=192.168.10.0/24 gateway=192.168.10.1 dns-server=8.8.8.8,8.8.4.4 \
    comment="VLAN 10 Admin Network"

# =====================================================
# CZĘŚĆ 5: KONFIGURACJA DHCP SERVER - VLAN 20 (Users)
# =====================================================

# Pula adresów IP dla VLAN 20
/ip pool
add name=pool20 ranges=192.168.20.100-192.168.20.200 comment="DHCP Pool VLAN 20"

# Serwer DHCP dla VLAN 20
/ip dhcp-server
add name=dhcp20 interface=vlan20 address-pool=pool20 disabled=no lease-time=1h

# Sieć DHCP dla VLAN 20
/ip dhcp-server network
add address=192.168.20.0/24 gateway=192.168.20.1 dns-server=8.8.8.8,8.8.4.4 \
    comment="VLAN 20 Users Network"

# =====================================================
# CZĘŚĆ 6: KONFIGURACJA DHCP SERVER - VLAN 30 (Guests)
# =====================================================

# Pula adresów IP dla VLAN 30
/ip pool
add name=pool30 ranges=192.168.30.100-192.168.30.200 comment="DHCP Pool VLAN 30"

# Serwer DHCP dla VLAN 30
/ip dhcp-server
add name=dhcp30 interface=vlan30 address-pool=pool30 disabled=no lease-time=30m

# Sieć DHCP dla VLAN 30 (krótsze lease dla gości)
/ip dhcp-server network
add address=192.168.30.0/24 gateway=192.168.30.1 dns-server=8.8.8.8,8.8.4.4 \
    comment="VLAN 30 Guests Network"

# Weryfikacja DHCP Server
/ip dhcp-server print
/ip dhcp-server network print

# =====================================================
# CZĘŚĆ 7: KONFIGURACJA DHCP CLIENT (WAN - ether1)
# =====================================================

# DHCP Client na ether1 (połączenie do Internetu)
/ip dhcp-client
add interface=ether1 disabled=no use-peer-dns=yes use-peer-ntp=yes \
    add-default-route=yes comment="WAN DHCP Client"

# Weryfikacja DHCP Client
/ip dhcp-client print detail

# =====================================================
# CZĘŚĆ 8: NAT (MASQUERADE) - Dostęp do Internetu
# =====================================================

# Masquerade (NAT) dla wszystkich VLAN-ów wychodzących na ether1
/ip firewall nat
add chain=srcnat out-interface=ether1 action=masquerade \
    comment="NAT for Internet Access"

# Weryfikacja NAT
/ip firewall nat print

# =====================================================
# CZĘŚĆ 9: FIREWALL - Izolacja VLAN-ów
# =====================================================

# Zezwól na established/related (odpowiedzi na połączenia)
/ip firewall filter
add chain=forward connection-state=established,related action=accept \
    comment="Allow established connections"

# Zezwól na ping do routera (input chain)
add chain=input protocol=icmp action=accept comment="Allow ping to router"

# Zablokuj komunikację VLAN 20 → VLAN 30
add chain=forward in-interface=vlan20 out-interface=vlan30 action=drop \
    comment="Block VLAN20 -> VLAN30"

# Zablokuj komunikację VLAN 30 → VLAN 20
add chain=forward in-interface=vlan30 out-interface=vlan20 action=drop \
    comment="Block VLAN30 -> VLAN20"

# Zablokuj komunikację VLAN 30 → VLAN 10 (goście nie mają dostępu do admina)
add chain=forward in-interface=vlan30 out-interface=vlan10 action=drop \
    comment="Block VLAN30 -> VLAN10"

# VLAN 10 (Admin) może komunikować się z wszystkimi - brak reguł blokujących

# Zezwól na dostęp do Internetu (ether1) ze wszystkich VLAN-ów
add chain=forward in-interface=vlan10 out-interface=ether1 action=accept \
    comment="VLAN10 -> Internet"
add chain=forward in-interface=vlan20 out-interface=ether1 action=accept \
    comment="VLAN20 -> Internet"
add chain=forward in-interface=vlan30 out-interface=ether1 action=accept \
    comment="VLAN30 -> Internet"

# Weryfikacja firewall
/ip firewall filter print

# =====================================================
# CZĘŚĆ 10: ZARZĄDZANIE - Ograniczenie dostępu
# =====================================================

# Ogranicz dostęp do Winbox/WebFig/SSH tylko z VLAN 10 (Admin)
/ip service
set winbox address=192.168.10.0/24
set www address=192.168.10.0/24
set www-ssl address=192.168.10.0/24
set ssh address=192.168.10.0/24

# Wyłącz niepotrzebne serwisy (zwiększ bezpieczeństwo)
set telnet disabled=yes
set ftp disabled=yes

# Weryfikacja serwisów
/ip service print

# =====================================================
# CZĘŚĆ 11: DODATKOWE ZABEZPIECZENIA (opcjonalnie)
# =====================================================

# Firewall: Zablokuj dostęp do routera z VLAN 20 i 30 (zarządzanie tylko z VLAN 10)
/ip firewall filter
add chain=input in-interface=vlan20 protocol=tcp dst-port=8291,80,443,22 action=drop \
    comment="Block management from VLAN20"
add chain=input in-interface=vlan30 protocol=tcp dst-port=8291,80,443,22 action=drop \
    comment="Block management from VLAN30"

# Zablokuj skanowanie portów (port scanning)
add chain=input protocol=tcp tcp-flags=fin,!syn,!rst,!psh,!ack,!urg action=drop \
    comment="Drop port scanners"

# Weryfikacja
/ip firewall filter print

# =====================================================
# CZĘŚĆ 12: ZAPISANIE KONFIGURACJI
# =====================================================

# Backup po zmianach
/system backup save name=vlan-dhcp-config

# Eksport konfiguracji tekstowej
/export file=vlan-dhcp-config

# =====================================================
# WERYFIKACJA KONFIGURACJI
# =====================================================

# Sprawdź interfejsy VLAN
/interface vlan print

# Sprawdź adresy IP
/ip address print

# Sprawdź DHCP Server
/ip dhcp-server print
/ip dhcp-server lease print

# Sprawdź DHCP Client (WAN)
/ip dhcp-client print detail

# Sprawdź NAT
/ip firewall nat print

# Sprawdź Firewall
/ip firewall filter print

# Sprawdź routing
/ip route print

# =====================================================
# TESTY
# =====================================================

# Test 1: Ping do gateway VLAN 10 (z komputera w VLAN 10)
# ping 192.168.10.1
# Oczekiwany wynik: ✅ Reply

# Test 2: Ping do gateway VLAN 20 (z komputera w VLAN 20)
# ping 192.168.20.1
# Oczekiwany wynik: ✅ Reply

# Test 3: Ping z VLAN 20 do VLAN 30 (powinien być zablokowany)
# ping 192.168.30.1
# Oczekiwany wynik: ❌ Timeout (zablokowany firewallem)

# Test 4: Ping do Internetu (z komputera w VLAN 20)
# ping 8.8.8.8
# Oczekiwany wynik: ✅ Reply (NAT działa)

# =====================================================
# KONIEC SKRYPTU
# =====================================================

# Gratulacje! Konfiguracja VLAN + DHCP Server + DHCP Client zakończona.
# 
# Następne kroki:
# 1. Podłącz komputery do D-Link (porty 2, 3, 4, 5)
# 2. Sprawdź, czy otrzymują IP z DHCP
# 3. Przetestuj izolację między VLAN-ami
# 4. Przetestuj dostęp do Internetu
#
# W razie problemów sprawdź:
# /log print
# /ip dhcp-server lease print
# /ip firewall filter print stats
