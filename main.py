from ulauncher.api.client.Extension import Extension
from ulauncher.api.client.EventListener import EventListener
from ulauncher.api.shared.event import KeywordQueryEvent, ItemEnterEvent
from ulauncher.api.shared.item.ExtensionResultItem import ExtensionResultItem
from ulauncher.api.shared.action.RenderResultListAction import RenderResultListAction
from ulauncher.api.shared.action.ExtensionCustomAction import ExtensionCustomAction
from ulauncher.api.shared.action.HideWindowAction import HideWindowAction
from ulauncher.api.shared.action.DoNothingAction import DoNothingAction
from ulauncher.api.shared.action.CopyToClipboardAction import CopyToClipboardAction
import http.client
import json
from datetime import timedelta, date, datetime


class uSnapp(Extension):

    def __init__(self):
        super().__init__()
        self.subscribe(KeywordQueryEvent, KeywordQueryEventListener())
        self.subscribe(ItemEnterEvent, ItemEnterEventListener())


class KeywordQueryEventListener(EventListener):

    def on_event(self, event, extension):
        items = []
        item = ExtensionResultItem(icon='images/icon.png',
                                   name='Shorten',
                                   description='Shorten URL',
                                   on_enter=ExtensionCustomAction(event.get_argument(), keep_app_open=True))
        
        items.append(item)
        return RenderResultListAction(items)

class ItemEnterEventListener(EventListener):

    def on_event(self, event, extension):
        data = event.get_data()
        timeNow = datetime.now() + timedelta(days=7)
        dateString = timeNow.isoformat("T")+"Z"

        baseURL = extension.preferences['base']
        conn = http.client.HTTPSConnection(baseURL)

        payload = "{\"data\":{\"originalUrl\":\"" + data + "\",\"userId\":\"" + extension.preferences['userId'] + "\",\"expiresAt\":\"" + dateString + "\"}}"

        headers = {
            'Content-Type': "application/json",
            'Authorization': "Bearer " + extension.preferences['token']
        }

        conn.request("POST", "/api/snapp/create", payload, headers)

        res = conn.getresponse()
        recdata = res.read()
        responseCode = res.status
        print("RESPONSE CODE: " + str(res.status))
        
        if (responseCode == 201):
            jsonData = json.loads(recdata)
            finalURL = "https://" + baseURL + "/" + jsonData['data']['shortcode']
            return RenderResultListAction([ExtensionResultItem(icon='images/icon.png',
                                                            name=finalURL,
                                                            description="Press enter to copy to clipboard",
                                                            on_enter=CopyToClipboardAction(finalURL))])
        else:
            return RenderResultListAction([ExtensionResultItem(icon='images/icon.png',
                                                            name="ERROR",
                                                            on_enter=DoNothingAction())])


if __name__ == '__main__':
    uSnapp().run()