from subprocess import check_output, DEVNULL, CREATE_NO_WINDOW, run, Popen
from Core.Data.data_manager import DataManager
from os.path import abspath
from sys import executable
from typing import Any

class Launcher:
    def __init__(self) -> None:
        self.__data_manager: DataManager = DataManager()
        self.__LAUNCHER_PATH: str = abspath(f"{self.__data_manager.UNPACKED_FOLDER_PATH}zapret\\zapret_launcher.cmd")
        self.__TASKNAME: str = "zapret_launched_by_Unleasher"
        
    def SilentLaunch(self, command: Any, easy_task: bool = True) -> None:
        function: Any = run if easy_task else Popen
        function(
            command,
            creationflags=CREATE_NO_WINDOW,
            stderr=DEVNULL,
            stdout=DEVNULL
        )

    def ChangeLaunchStatus(self, activate: bool) -> None:
        if activate:
            self.SilentLaunch(["cmd.exe", "/c", self.__LAUNCHER_PATH], False)
            return
        
        if self.CheckIfZapretIsRunning():
            for command in [["taskkill", "/F", "/IM", "winws2.exe"], ["sc", "stop", "WinDivert"]]:
                self.SilentLaunch(command)

    def CheckIfZapretIsRunning(self) -> bool:
        return "winws2.exe" in check_output("tasklist", text=True, creationflags=CREATE_NO_WINDOW).lower()

    def ChangeAutoloaderStatus(self, activate: bool) -> None:
        self.SilentLaunch(["schtasks", "/Create", "/TN", self.__TASKNAME, "/TR", self.__LAUNCHER_PATH, "/SC", "ONLOGON", "/RL", "HIGHEST", "/RU", "SYSTEM", "/F"]
        if activate else ["schtasks", "/Delete", "/TN", self.__TASKNAME, "/F"])

    def CreateLink(self) -> None:
        self.SilentLaunch(["powershell", "-NoProfile", "-Command",
            f"$temp=(New-Object -COM WScript.Shell).CreateShortcut(\"{self.__data_manager.LINK_PATH}\");$temp.TargetPath=\"{executable}\";$temp.Save()"])