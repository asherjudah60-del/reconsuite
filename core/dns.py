import socket
from typing import Dict, List, Optional


class DNSTools:
    @staticmethod
    def reverse_lookup(ip: str, timeout: float = 5.0) -> Optional[str]:
        try:
            hostname, _, _ = socket.gethostbyaddr(ip)
            return hostname
        except socket.herror:
            return None
        except socket.timeout:
            return None
        except Exception:
            return None

    @staticmethod
    def forward_lookup(hostname: str, timeout: float = 5.0) -> Optional[str]:
        try:
            ip = socket.gethostbyname(hostname)
            return ip
        except socket.gaierror:
            return None
        except socket.timeout:
            return None
        except Exception:
            return None

    @staticmethod
    def get_a_record(hostname: str) -> Optional[str]:
        try:
            return socket.gethostbyname(hostname)
        except Exception:
            return None

    @staticmethod
    def get_mx_records(hostname: str) -> List[Dict[str, str | int]]:
        try:
            import dns.resolver
            
            records = []
            try:
                mx_records = dns.resolver.resolve(hostname, "MX")
                for mx in sorted(mx_records, key=lambda x: x.preference):
                    records.append({
                        "priority": mx.preference,
                        "exchange": str(mx.exchange),
                    })
            except Exception:
                pass
            
            return records
        except ImportError:
            return []

    @staticmethod
    def get_txt_records(hostname: str) -> List[str]:
        try:
            import dns.resolver
            
            records = []
            try:
                txt_records = dns.resolver.resolve(hostname, "TXT")
                for txt in txt_records:
                    records.append(str(txt))
            except Exception:
                pass
            
            return records
        except ImportError:
            return []

    @staticmethod
    def enumerate_subdomains_simple(domain: str, wordlist: Optional[List[str]] = None) -> List[str]:
        if not wordlist:
            wordlist = [
                "www", "mail", "ftp", "localhost", "webmail",
                "smtp", "pop", "ns1", "webdisk", "ns2", "cpanel",
                "whm", "autodiscover", "autoconfig", "m", "imap",
            ]
        
        found = []
        for subdomain in wordlist:
            try:
                full_domain = f"{subdomain}.{domain}"
                ip = socket.gethostbyname(full_domain)
                found.append({"subdomain": full_domain, "ip": ip})
            except (socket.gaierror, socket.timeout):
                pass
            except Exception:
                pass
        
        return found

    @staticmethod
    def get_dns_info(hostname: str, timeout: float = 5.0) -> Dict:
        result = {
            "hostname": hostname,
            "a_record": DNSTools.get_a_record(hostname),
            "reverse": None,
            "mx_records": DNSTools.get_mx_records(hostname),
            "txt_records": DNSTools.get_txt_records(hostname),
        }
        
        if result["a_record"]:
            result["reverse"] = DNSTools.reverse_lookup(result["a_record"], timeout)
        
        return result
