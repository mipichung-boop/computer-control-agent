"""
System Monitor
Monitors CPU, memory, disk usage, and running processes
"""

import psutil
import platform
from datetime import datetime
from typing import Dict, List


class SystemMonitor:
    """Monitor system resources"""

    def __init__(self):
        self.system_info = self._get_system_info()

    def _get_system_info(self) -> Dict:
        """Get static system information"""
        return {
            "platform": platform.platform(),
            "processor": platform.processor(),
            "machine": platform.machine(),
            "python_version": platform.python_version(),
        }

    def get_system_stats(self) -> Dict:
        """
        Get current system statistics

        Returns:
            Dict with CPU, memory, disk info
        """
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()

            # Memory
            memory = psutil.virtual_memory()

            # Disk
            disk = psutil.disk_usage("/")

            # Battery (if available)
            try:
                battery = psutil.sensors_battery()
                battery_info = {
                    "percent": battery.percent if battery else None,
                    "plugged": battery.power_plugged if battery else None,
                    "time_left": battery.secsleft
                    if battery and battery.secsleft != -1
                    else None,
                }
            except:
                battery_info = None

            return {
                "success": True,
                "timestamp": datetime.now().isoformat(),
                "cpu": {
                    "percent": cpu_percent,
                    "cores": cpu_count,
                    "frequency_mhz": cpu_freq.current if cpu_freq else None,
                },
                "memory": {
                    "total_gb": round(memory.total / (1024**3), 2),
                    "available_gb": round(memory.available / (1024**3), 2),
                    "used_gb": round(memory.used / (1024**3), 2),
                    "percent": memory.percent,
                },
                "disk": {
                    "total_gb": round(disk.total / (1024**3), 2),
                    "used_gb": round(disk.used / (1024**3), 2),
                    "free_gb": round(disk.free / (1024**3), 2),
                    "percent": round((disk.used / disk.total) * 100, 1),
                },
                "battery": battery_info,
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_process_list(self, limit: int = 20) -> Dict:
        """
        Get list of running processes

        Args:
            limit: Maximum number of processes to return

        Returns:
            Dict with process list
        """
        try:
            processes = []
            for proc in psutil.process_iter(
                ["pid", "name", "cpu_percent", "memory_info", "status"]
            ):
                try:
                    pinfo = proc.info
                    processes.append(
                        {
                            "pid": pinfo["pid"],
                            "name": pinfo["name"],
                            "cpu_percent": pinfo["cpu_percent"] or 0.0,
                            "memory_mb": round(
                                pinfo["memory_info"].rss / 1024 / 1024, 2
                            ),
                            "status": pinfo["status"],
                        }
                    )
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass

            # Sort by CPU usage
            processes.sort(key=lambda x: x["cpu_percent"], reverse=True)

            return {
                "success": True,
                "processes": processes[:limit],
                "total_count": len(processes),
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_top_processes_by_memory(self, limit: int = 10) -> Dict:
        """Get processes using most memory"""
        try:
            processes = []
            for proc in psutil.process_iter(["pid", "name", "memory_info"]):
                try:
                    pinfo = proc.info
                    processes.append(
                        {
                            "pid": pinfo["pid"],
                            "name": pinfo["name"],
                            "memory_mb": round(
                                pinfo["memory_info"].rss / 1024 / 1024, 2
                            ),
                        }
                    )
                except:
                    pass

            processes.sort(key=lambda x: x["memory_mb"], reverse=True)

            return {"success": True, "processes": processes[:limit]}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_network_stats(self) -> Dict:
        """Get network statistics"""
        try:
            net_io = psutil.net_io_counters()

            return {
                "success": True,
                "bytes_sent": net_io.bytes_sent,
                "bytes_recv": net_io.bytes_recv,
                "packets_sent": net_io.packets_sent,
                "packets_recv": net_io.packets_recv,
                "sent_mb": round(net_io.bytes_sent / (1024**2), 2),
                "recv_mb": round(net_io.bytes_recv / (1024**2), 2),
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_boot_time(self) -> Dict:
        """Get system boot time"""
        try:
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot_time

            return {
                "success": True,
                "boot_time": boot_time.isoformat(),
                "uptime_seconds": uptime.total_seconds(),
                "uptime_formatted": str(uptime).split(".")[0],  # Remove microseconds
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_full_report(self) -> Dict:
        """Get complete system report"""
        return {
            "success": True,
            "system_info": self.system_info,
            "stats": self.get_system_stats(),
            "top_processes": self.get_process_list(10),
            "network": self.get_network_stats(),
            "boot": self.get_boot_time(),
        }

    def format_stats_message(self) -> str:
        """Format system stats as a message for Telegram"""
        stats = self.get_system_stats()

        if not stats.get("success"):
            return "❌ Failed to get system stats"

        cpu = stats["cpu"]
        memory = stats["memory"]
        disk = stats["disk"]
        boot = self.get_boot_time()

        lines = [
            "📊 **System Status**",
            "",
            f"**CPU:** {cpu['percent']}% ({cpu['cores']} cores)",
            f"**Memory:** {memory['used_gb']:.1f}/{memory['total_gb']:.1f} GB ({memory['percent']}%)",
            f"**Disk:** {disk['used_gb']:.1f}/{disk['total_gb']:.1f} GB ({disk['percent']}%)",
        ]

        if boot.get("success"):
            lines.append(f"**Uptime:** {boot['uptime_formatted']}")

        return "\n".join(lines)
