from selenium import webdriver

driver = webdriver.Chrome()
driver.get("http://localhost:5173")
print(driver.title)
driver.quit()
