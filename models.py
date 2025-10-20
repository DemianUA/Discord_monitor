from dataclasses import dataclass
from typing import Optional, Dict, List


@dataclass
class DiscordProxyConfig:
    host: str
    port: int
    username: Optional[str] = None
    password: Optional[str] = None
    protocol: str = "http"

    @property
    def url(self) -> str:
        auth = f"{self.username}:{self.password}@" if self.username and self.password else ""
        return f"{self.protocol}://{auth}{self.host}:{self.port}"


@dataclass
class DiscordAccount:
    token: str
    headers: Dict[str, str]
    proxy: Optional[DiscordProxyConfig] = None


@dataclass
class ChannelInfo:
    id: str
    name: str
    description: str
    last_message_id: Optional[str] = None


@dataclass
class Message:
    id: str
    content: str
    author_id: str
    author_name: str
    channel_id: str
    timestamp: str
    referenced_message_id: Optional[str] = None