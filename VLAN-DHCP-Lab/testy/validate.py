#!/usr/bin/env python3
"""
Skrypt walidacyjny dla laboratorium VLAN i DHCP
Automatycznie sprawdza konfigurację MikroTik RouterOS 6.49

Wymagania:
- Python 3.7+
- librouteros (pip install librouteros)
- ping3 (pip install ping3)

Użycie:
    python validate.py --host 192.168.10.1 --user admin --password <hasło>
"""

import sys
import argparse
import subprocess
from typing import Dict, List, Tuple

try:
    import librouteros
    from librouteros import connect
    from librouteros.query import Key
except ImportError:
    print("❌ Błąd: Brak biblioteki 'librouteros'")
    print("Zainstaluj: pip install librouteros")
    sys.exit(1)

try:
    from ping3 import ping
except ImportError:
    print("⚠️ Uwaga: Brak biblioteki 'ping3' - testy ping będą pominięte")
    print("Zainstaluj: pip install ping3")
    ping = None


class MikroTikValidator:
    """Walidator konfiguracji MikroTik"""
    
    def __init__(self, host: str, username: str, password: str):
        self.host = host
        self.username = username
        self.password = password
        self.api = None
        self.results = []
        
    def connect(self) -> bool:
        """Połącz się z MikroTik przez API"""
        try:
            print(f"🔌 Łączenie z {self.host}...")
            self.api = connect(
                host=self.host,
                username=self.username,
                password=self.password,
                port=8728
            )
            print("✅ Połączono")
            return True
        except Exception as e:
            print(f"❌ Błąd połączenia: {e}")
            return False
    
    def test_vlan_interfaces(self) -> bool:
        """Test 1: Sprawdź interfejsy VLAN"""
        print("\n📝 Test 1: Interfejsy VLAN")
        try:
            vlans = self.api.path('/interface/vlan')
            vlan_list = list(vlans)
            
            expected_vlans = {
                'vlan10': 10,
                'vlan20': 20,
                'vlan30': 30
            }
            
            found_vlans = {}
            for vlan in vlan_list:
                name = vlan.get('name', '')
                vlan_id = vlan.get('vlan-id', 0)
                if name in expected_vlans:
                    found_vlans[name] = vlan_id
            
            success = True
            for name, expected_id in expected_vlans.items():
                if name in found_vlans:
                    if found_vlans[name] == expected_id:
                        print(f"  ✅ {name}: VLAN ID {expected_id}")
                    else:
                        print(f"  ❌ {name}: VLAN ID {found_vlans[name]} (oczekiwano {expected_id})")
                        success = False
                else:
                    print(f"  ❌ {name}: brak interfejsu")
                    success = False
            
            self.results.append(("Interfejsy VLAN", success))
            return success
            
        except Exception as e:
            print(f"  ❌ Błąd: {e}")
            self.results.append(("Interfejsy VLAN", False))
            return False
    
    def test_ip_addresses(self) -> bool:
        """Test 2: Sprawdź adresy IP"""
        print("\n📝 Test 2: Adresy IP")
        try:
            addresses = self.api.path('/ip/address')
            addr_list = list(addresses)
            
            expected_addresses = {
                'vlan10': '192.168.10.1/24',
                'vlan20': '192.168.20.1/24',
                'vlan30': '192.168.30.1/24'
            }
            
            found_addresses = {}
            for addr in addr_list:
                interface = addr.get('interface', '')
                address = addr.get('address', '')
                if interface in expected_addresses:
                    found_addresses[interface] = address
            
            success = True
            for interface, expected_addr in expected_addresses.items():
                if interface in found_addresses:
                    if found_addresses[interface] == expected_addr:
                        print(f"  ✅ {interface}: {expected_addr}")
                    else:
                        print(f"  ❌ {interface}: {found_addresses[interface]} (oczekiwano {expected_addr})")
                        success = False
                else:
                    print(f"  ❌ {interface}: brak adresu IP")
                    success = False
            
            self.results.append(("Adresy IP", success))
            return success
            
        except Exception as e:
            print(f"  ❌ Błąd: {e}")
            self.results.append(("Adresy IP", False))
            return False
    
    def test_dhcp_servers(self) -> bool:
        """Test 3: Sprawdź serwery DHCP"""
        print("\n📝 Test 3: Serwery DHCP")
        try:
            dhcp_servers = self.api.path('/ip/dhcp-server')
            server_list = list(dhcp_servers)
            
            expected_servers = ['dhcp10', 'dhcp20', 'dhcp30']
            found_servers = [s.get('name', '') for s in server_list]
            
            success = True
            for server_name in expected_servers:
                if server_name in found_servers:
                    # Sprawdź, czy serwer jest włączony
                    server = next((s for s in server_list if s.get('name') == server_name), None)
                    if server and server.get('disabled') == 'false':
                        print(f"  ✅ {server_name}: aktywny")
                    else:
                        print(f"  ⚠️ {server_name}: wyłączony")
                        success = False
                else:
                    print(f"  ❌ {server_name}: nie istnieje")
                    success = False
            
            self.results.append(("Serwery DHCP", success))
            return success
            
        except Exception as e:
            print(f"  ❌ Błąd: {e}")
            self.results.append(("Serwery DHCP", False))
            return False
    
    def test_dhcp_client(self) -> bool:
        """Test 4: Sprawdź klienta DHCP (WAN)"""
        print("\n📝 Test 4: DHCP Client (WAN)")
        try:
            dhcp_clients = self.api.path('/ip/dhcp-client')
            client_list = list(dhcp_clients)
            
            # Szukamy klienta na ether1
            ether1_client = next((c for c in client_list if c.get('interface') == 'ether1'), None)
            
            if ether1_client:
                status = ether1_client.get('status', '')
                address = ether1_client.get('address', 'brak')
                
                if status == 'bound':
                    print(f"  ✅ DHCP Client: aktywny (IP: {address})")
                    self.results.append(("DHCP Client WAN", True))
                    return True
                else:
                    print(f"  ⚠️ DHCP Client: status {status}")
                    self.results.append(("DHCP Client WAN", False))
                    return False
            else:
                print(f"  ❌ DHCP Client: brak na ether1")
                self.results.append(("DHCP Client WAN", False))
                return False
                
        except Exception as e:
            print(f"  ❌ Błąd: {e}")
            self.results.append(("DHCP Client WAN", False))
            return False
    
    def test_nat(self) -> bool:
        """Test 5: Sprawdź NAT (masquerade)"""
        print("\n📝 Test 5: NAT (masquerade)")
        try:
            nat_rules = self.api.path('/ip/firewall/nat')
            rule_list = list(nat_rules)
            
            # Szukamy reguły masquerade na ether1
            masq_rule = next((r for r in rule_list 
                            if r.get('action') == 'masquerade' 
                            and r.get('out-interface') == 'ether1'), None)
            
            if masq_rule:
                print(f"  ✅ NAT (masquerade): skonfigurowany")
                self.results.append(("NAT", True))
                return True
            else:
                print(f"  ❌ NAT (masquerade): brak reguły")
                self.results.append(("NAT", False))
                return False
                
        except Exception as e:
            print(f"  ❌ Błąd: {e}")
            self.results.append(("NAT", False))
            return False
    
    def test_firewall(self) -> bool:
        """Test 6: Sprawdź firewall (izolacja VLAN)"""
        print("\n📝 Test 6: Firewall (izolacja VLAN)")
        try:
            filter_rules = self.api.path('/ip/firewall/filter')
            rule_list = list(filter_rules)
            
            # Sprawdź regułę blokującą VLAN 20 → VLAN 30
            block_20_30 = any(
                r.get('in-interface') == 'vlan20' and 
                r.get('out-interface') == 'vlan30' and 
                r.get('action') == 'drop'
                for r in rule_list
            )
            
            # Sprawdź regułę blokującą VLAN 30 → VLAN 20
            block_30_20 = any(
                r.get('in-interface') == 'vlan30' and 
                r.get('out-interface') == 'vlan20' and 
                r.get('action') == 'drop'
                for r in rule_list
            )
            
            success = True
            if block_20_30:
                print(f"  ✅ Blokada VLAN 20 → VLAN 30")
            else:
                print(f"  ❌ Brak blokady VLAN 20 → VLAN 30")
                success = False
            
            if block_30_20:
                print(f"  ✅ Blokada VLAN 30 → VLAN 20")
            else:
                print(f"  ❌ Brak blokady VLAN 30 → VLAN 20")
                success = False
            
            self.results.append(("Firewall (izolacja)", success))
            return success
                
        except Exception as e:
            print(f"  ❌ Błąd: {e}")
            self.results.append(("Firewall (izolacja)", False))
            return False
    
    def test_ping_gateways(self) -> bool:
        """Test 7: Ping do gateway VLAN"""
        print("\n📝 Test 7: Ping do gateway VLAN")
        
        if ping is None:
            print("  ⚠️ Pominięto (brak biblioteki ping3)")
            return True
        
        gateways = {
            'VLAN 10': '192.168.10.1',
            'VLAN 20': '192.168.20.1',
            'VLAN 30': '192.168.30.1'
        }
        
        success = True
        for name, ip in gateways.items():
            try:
                result = ping(ip, timeout=2)
                if result is not None and result < 1.0:  # < 1 sekunda
                    print(f"  ✅ {name} ({ip}): {result*1000:.1f} ms")
                else:
                    print(f"  ❌ {name} ({ip}): timeout")
                    success = False
            except Exception as e:
                print(f"  ❌ {name} ({ip}): błąd ({e})")
                success = False
        
        self.results.append(("Ping do gateway", success))
        return success
    
    def print_summary(self):
        """Wyświetl podsumowanie testów"""
        print("\n" + "="*60)
        print("📊 PODSUMOWANIE TESTÓW")
        print("="*60)
        
        passed = sum(1 for _, success in self.results if success)
        total = len(self.results)
        
        for test_name, success in self.results:
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"{status:12} {test_name}")
        
        print("="*60)
        percentage = (passed / total * 100) if total > 0 else 0
        print(f"Wynik: {passed}/{total} testów zaliczonych ({percentage:.0f}%)")
        
        if percentage == 100:
            print("🎉 Konfiguracja pełna i poprawna!")
        elif percentage >= 80:
            print("⚠️ Konfiguracja prawie poprawna - sprawdź błędy")
        else:
            print("❌ Konfiguracja wymaga poprawek")
        
        return percentage >= 80
    
    def run_all_tests(self) -> bool:
        """Uruchom wszystkie testy"""
        if not self.connect():
            return False
        
        try:
            self.test_vlan_interfaces()
            self.test_ip_addresses()
            self.test_dhcp_servers()
            self.test_dhcp_client()
            self.test_nat()
            self.test_firewall()
            self.test_ping_gateways()
            
            return self.print_summary()
            
        except Exception as e:
            print(f"\n❌ Błąd podczas testów: {e}")
            return False
        finally:
            if self.api:
                self.api.close()


def main():
    parser = argparse.ArgumentParser(
        description="Walidator konfiguracji VLAN i DHCP na MikroTik"
    )
    parser.add_argument(
        '--host',
        default='192.168.10.1',
        help='Adres IP MikroTik (domyślnie: 192.168.10.1)'
    )
    parser.add_argument(
        '--user',
        default='admin',
        help='Nazwa użytkownika (domyślnie: admin)'
    )
    parser.add_argument(
        '--password',
        required=True,
        help='Hasło do MikroTik'
    )
    
    args = parser.parse_args()
    
    print("="*60)
    print("🔍 WALIDATOR KONFIGURACJI VLAN I DHCP")
    print("="*60)
    print(f"Host: {args.host}")
    print(f"User: {args.user}")
    print("="*60)
    
    validator = MikroTikValidator(args.host, args.user, args.password)
    success = validator.run_all_tests()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
