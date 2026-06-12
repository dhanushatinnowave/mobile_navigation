from pydantic import BaseModel
from typing import Optional


class BaseComponent(BaseModel):
    type: str


class SettingItem(BaseComponent):
    type: str = "setting_item"

    title: str
    summary: Optional[str] = None

    clickable: bool = True

    resource_id: Optional[str] = None


class Toggle(BaseComponent):
    type: str = "toggle"

    title: str

    checked: bool

    resource_id: Optional[str] = None


class Button(BaseComponent):
    type: str = "button"

    text: str

    resource_id: Optional[str] = None


class Header(BaseComponent):
    type: str = "header"

    title: str


class ScrollContainer(BaseComponent):
    type: str = "scroll_container"

    resource_id: Optional[str] = None


class Section(BaseComponent):
    type: str = "section"

    title: Optional[str] = None