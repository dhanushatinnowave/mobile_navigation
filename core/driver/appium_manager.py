from appium import webdriver
from appium.options.android import UiAutomator2Options

class AppiumManager:

    def create_driver(self):
        # Code to start Appium server
        try:
            options = UiAutomator2Options().load_capabilities({
                "platformName": "Android",
                "appium:automationName": "UiAutomator2",
                "appium:deviceName": "emulator-5554",
                "appium:platformVersion": "16",
                "appium:appPackage": "com.android.settings",
                "appium:appActivity": ".Settings"
            })

            driver = webdriver.Remote(
                "http://127.0.0.1:4723",
                options=options
            )

            print("Appium driver created successfully.")
            return driver
        except Exception as e:
            print(f"Error occurred while creating Appium driver: {e}")
            raise

    def stop_driver(self, driver):
        # Code to stop Appium server
        driver.quit()
        print("Appium driver stopped successfully.")