from requests import get
from os.path import abspath
from Core.Data.data_manager import DataManager
from Core.Launcher.zapret_launcher import Launcher

class DataGainer:
    def __init__(self) -> None:
        self.__data_manager: DataManager = DataManager()
        self.__lua_path: str = abspath(f"{self.__data_manager.UNPACKED_FOLDER_PATH}zapret\\lua") + "\\"
        self.__DATA_TABLE: dict[str, str] = {
            "%BIN%" : abspath(f"{self.__data_manager.UNPACKED_FOLDER_PATH}zapret\\executable") + "\\",
            "%LISTS%" : abspath(f"{self.__data_manager.UNPACKED_FOLDER_PATH}zapret\\lists") + "\\",
            "%LUA%": self.__lua_path,
            "%GameFilterTCP%": "12",
            "%GameFilterUDP%": "12",
            "%YoutubeWSOptions%": f"--wf-tcp-empty=1 --ipcache-hostname=1 --lua-init=@\"{self.__lua_path}wssize-compensate.lua\" --lua-init=@\"{self.__lua_path}wssize-retry.lua\"",
            "%YoutubeWSProfile%": "--name=GooglevideoWS --filter-tcp=443 --hostlist-domains=googlevideo.com --payload=all --in-range=-s1 --lua-desync=wssize_first_retry --lua-desync=wssize_compensate --in-range=x --lua-desync=wssize:wsize=1:scale=1 --payload=tls_client_hello --lua-desync=multidisorder:pos=1,midsld-1:ip_id=zero --new",
            " ^": "",
            "\n": "",
        }
        self.__zapret_launcher: Launcher = Launcher()

    def UpdateSettings(self, filename: str = None) -> bool:
        filename = filename or self.__data_manager.ExtractData("setting")
        filename += ".bat"
        was_activated: bool = self.__data_manager.ExtractData("active")

        try:
            settings_raw: str = get("https://raw.githubusercontent.com/Flowseal/zapret-discord-youtube/refs/heads/main/" + filename).content.decode("utf-8")
            
            for old, new in self.__DATA_TABLE.items():
                settings_raw = settings_raw.replace(old, new, -1)
            
            settings: list[str] = settings_raw.split("--")[1:]
            self.__data_manager.InsertData("setting", filename[:-4])

            if was_activated:
                self.__zapret_launcher.ChangeLaunchStatus(False)

            with open(f"{self.__data_manager.UNPACKED_FOLDER_PATH}zapret\\zapret_launcher.cmd", "w", encoding="utf-8") as file:
                file.write(f"chcp 65001 > nul\ncd /d \"{self.__data_manager.UNPACKED_FOLDER_PATH}zapret\\executable\"\nwinws2.exe --{" --".join(settings)}")

            if was_activated:
                self.__zapret_launcher.ChangeLaunchStatus(True)
        except:
            return False
        return True

    def GetSettings(self) -> list[str]:
        settings_list: list[str] = []

        for i in get("https://api.github.com/repos/Flowseal/zapret-discord-youtube/contents?ref=main").json():
            setting_name: str = i['name']
            if "general" in setting_name:
                settings_list.append(setting_name[:-4])

        return settings_list

    def CheckForUpdates(self) -> bool:
        try:
            current_version: str = get("https://raw.githubusercontent.com/Flowseal/zapret-discord-youtube/main/.service/version.txt").content.decode("utf-8")
            if self.__data_manager.ExtractData("version") != current_version:
                self.__data_manager.InsertData("version", current_version)
                return True
            return False
        except:
            return False