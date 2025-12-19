import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoAlertPresentException, NoSuchElementException

BASE_URL = "http://hauiproj.somee.com"

USER = "abc"
PASS = "abc"


def wait_and_find(driver, by, value):
    return WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((by, value))
    )

def login(driver):
    driver.get(f"{BASE_URL}/Dangnhap.aspx")
    wait_and_find(driver, By.NAME, "ctl00$ContentPlaceHolder1$txtTaikhoan").send_keys(USER)
    wait_and_find(driver, By.NAME, "ctl00$ContentPlaceHolder1$txtMatkhau").send_keys(PASS)
    wait_and_find(driver, By.XPATH, "//a[@id='ContentPlaceHolder1_btDangnhap']").click()

def add_any_product(driver):
    #Thêm sản phẩm bất kỳ vào giỏ hàng
    driver.get(f"{BASE_URL}/Kinhmat.aspx")
    try:
        wait_and_find(driver, By.ID, "ContentPlaceHolder1_DataList1_Image1_0").click()
        wait_and_find(driver, By.ID, "ContentPlaceHolder1_Datalist1_btnThemVaoGio_0").click()
    except Exception as e:
        print(f"Không thể thêm sản phẩm: {e}")

def add_any_product1000(driver):
    #Thêm sản phẩm bất kỳ vào giỏ hàng với số lượng cố định là 1000
    driver.get(f"{BASE_URL}/Kinhmat.aspx")

    try:
        wait_and_find(driver, By.ID, "ContentPlaceHolder1_DataList1_Image1_0").click()
        quantity_input = wait_and_find(driver, By.ID, "ContentPlaceHolder1_Datalist1_txtSoLuong_0")
        quantity_input.clear()  # Xóa số 1 mặc định
        quantity_input.send_keys("1000")

        wait_and_find(driver, By.ID, "ContentPlaceHolder1_Datalist1_btnThemVaoGio_0").click()
        print("Đã nhập số lượng 1000 và thêm vào giỏ hàng thành công.")
    except Exception as e:
        print(f"Không thể thêm sản phẩm: {e}")

def go_to_checkout(driver):
    #Vào trang thanh toán từ giỏ hàng
    driver.get(f"{BASE_URL}/Giohang.aspx")
    wait_and_find(driver, By.ID, "ContentPlaceHolder1_btnThanhToan").click()

def fill_form_checkout(driver, name, address, phone, email, note):
    #Điền thông tin form thanh toán (Chỉ điền trường không None)
    if name is not None:
        elem = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_txtTen_0")
        elem.clear()
        elem.send_keys(name)

    if address is not None:
        elem = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_txtDiaChi_0")
        elem.clear()
        elem.send_keys(address)

    if phone is not None:
        elem = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_txtDienThoai_0")
        elem.clear()
        elem.send_keys(phone)

    if email is not None:

        elem = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_txtEmail_0")
        elem.clear()
        elem.send_keys(email)

    if note is not None:

        elem = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_txtGhiChu_0")
        elem.clear()
        elem.send_keys(note)



def submit_order(driver):
    button = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_btnThanhToan_0")
    driver.execute_script("arguments[0].click();", button)



@pytest.fixture
def driver():
    driver = webdriver.Chrome()
    driver.maximize_window()
    driver.delete_all_cookies()
    yield driver
    driver.quit()


# 9 TEST CASES CHỨC NĂNG ĐẶT MUA
# TC01: Đặt hàng thành công
def test_tc01_dathang_thanhcong(driver):
    login(driver)
    add_any_product(driver)
    go_to_checkout(driver)

    fill_form_checkout(driver, "Nguyễn Lộc", "Hà Nội", "0392767836", "loc@gmail.com", "Hàng dễ vỡ")
    submit_order(driver)

    error_element = wait_and_find(driver, By.ID, "ContentPlaceHolder1_lblThanhCong")
    actual_message = error_element.text.strip()
    assert error_element.is_displayed(), "Đặt hàng thành công!"
    expected_message = "Đặt hàng thành công!"
    assert actual_message == expected_message, f"Lỗi: Mong đợi '{expected_message}' nhưng thực tế web hiển thị '{actual_message}'"


# TC02: Giỏ hàng rỗng
def test_tc02_dathang_giohang_rong(driver):
    login(driver)
    driver.get(f"{BASE_URL}/Giohang.aspx")
    try:
        wait_and_find(driver, By.LINK_TEXT, "Thanh toán").click()
    except:
        pass
    # Xác minh: Kiểm tra thông báo giỏ hàng rỗng hoặc không chuyển trang
    assert "Giohang.aspx" in driver.current_url or "trống" in driver.find_element(By.TAG_NAME, "body").text.lower()


# TC03: Chưa đăng nhập (Kiểm tra chuyển hướng)
def test_tc03_dathang_chua_login(driver):
    driver.get(f"{BASE_URL}/Giohang.aspx")
    add_any_product(driver)
    wait_and_find(driver, By.ID, "ContentPlaceHolder1_btnThanhToan").click()
    error_element = wait_and_find(driver, By.ID, "ContentPlaceHolder1_lblThongBao2")
    actual_message = error_element.text.strip()
    expected_message = "Vui lòng đăng ký hoặc đăng nhập để thực hiện thanh toán!"
    assert actual_message == expected_message, f"Lỗi: Mong đợi '{expected_message}' nhưng thực tế web hiển thị '{actual_message}'"


# TC04: Thiếu Họ Tên (Required field)
def test_tc04_thieu_hoten(driver):
    login(driver)
    add_any_product(driver)
    go_to_checkout(driver)
    fill_form_checkout(driver, "", "Ha Noi", "0392767836", "loc@gmail.com", "Hàng dễ vỡ")
    submit_order(driver)

    error_element = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_lblThongBao_0")
    actual_message = error_element.text.strip()
    assert error_element.is_displayed(), "Nhập tên!"
    expected_message = "Nhập tên!"
    assert actual_message == expected_message, f"Lỗi: Mong đợi '{expected_message}' nhưng thực tế web hiển thị '{actual_message}'"

# TC05: Thiếu Địa Chỉ (Required field)
def test_tc05_thieu_diachi(driver):
    login(driver)
    add_any_product(driver)
    go_to_checkout(driver)

    fill_form_checkout(driver, "Nguyễn Lộc", "", "0392767836", "loc@gmail.com", "Hàng dễ vỡ")
    submit_order(driver)

    error_element = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_lblThongBao_0")
    actual_message = error_element.text.strip()
    assert error_element.is_displayed(), "Nhập địa chỉ"
    expected_message = "Nhập địa chỉ"
    assert actual_message == expected_message, f"Lỗi: Mong đợi '{expected_message}' nhưng thực tế web hiển thị '{actual_message}'"


# TC06: Thiếu Số Điện Thoại (Required field)
def test_tc06_thieu_sdt(driver):
    login(driver)
    add_any_product(driver)
    go_to_checkout(driver)

    fill_form_checkout(driver, "Nguyễn Lộc", "Hà Nội", "", "loc@gmail.com", "Hàng dễ vỡ")
    submit_order(driver)

    error_element = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_lblThongBao_0")
    actual_message = error_element.text.strip()
    assert error_element.is_displayed(), "Nhập SĐT!"
    expected_message = "Nhập SĐT!"
    assert actual_message == expected_message, f"Lỗi: Mong đợi '{expected_message}' nhưng thực tế web hiển thị '{actual_message}'"


# TC07: Thiếu email
def test_tc07_thieu_email(driver):
    login(driver)
    add_any_product(driver)
    go_to_checkout(driver)

    fill_form_checkout(driver, "Nguyễn Lộc", "Hà Nội", "0392767836", "", "Hàng dễ vỡ")

    submit_order(driver)
    error_element = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_lblThongBao_0")
    actual_message = error_element.text.strip()
    assert error_element.is_displayed(), "Nhập email!"
    expected_message = "Nhập email!"
    assert actual_message == expected_message, f"Lỗi: Mong đợi '{expected_message}' nhưng thực tế web hiển thị '{actual_message}'"

# TC08: Thiếu ghi chú
def test_tc08_thieu_ghichu(driver):
    login(driver)
    add_any_product(driver)
    go_to_checkout(driver)

    fill_form_checkout(driver, "Nguyễn Lộc", "Hà Nội", "0392767836", "loc@gmail.com", "")

    submit_order(driver)
    error_element = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_lblThongBao_0")
    actual_message = error_element.text.strip()
    assert error_element.is_displayed(), "Nhập ghi chú!"
    expected_message = "Nhập ghi chú!"
    assert actual_message == expected_message, f"Lỗi: Mong đợi '{expected_message}' nhưng thực tế web hiển thị '{actual_message}'"


# TC09: Đặt mua quá số lượng sản phẩm
def test_tc09_mua_qua_so_luong(driver):
    login(driver)
    add_any_product1000(driver)
    go_to_checkout(driver)

    fill_form_checkout(driver, "Nguyễn Lộc", "Hà Nội", "0392767836", "loc@gmail.com", "Hàng dễ vỡ")
    submit_order(driver)
    error_element = wait_and_find(driver, By.ID, "ContentPlaceHolder1_dtlThongTinUser_lblThongBao_0")
    actual_message = error_element.text.strip()
    assert error_element.is_displayed(), "Đặt hàng không thành công!"
    expected_message = "Đặt hàng không thành công!"
    assert actual_message == expected_message, f"Lỗi: Mong đợi '{expected_message}' nhưng thực tế web hiển thị '{actual_message}'"


