from data.Json_Storage import Json_Storage
from social.Social_Module import Social_Module
from social.Social_UI import Social_UI


def main():
    storage = Json_Storage("data/social_ui_test.json")

    if not storage.loadData():
        print("Could not load the social data.")
        return

    social = Social_Module(storage)
    socialUI = Social_UI(social)
    socialUI.show()


if __name__ == "__main__":
    main()