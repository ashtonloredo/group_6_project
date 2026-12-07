from luma.core.interface.serial import i2c
from luma.core.render import canvas
from luma.oled.device import ssd1306
from time import sleep

def display_text(device_address, message, coor, duration):
    serial = i2c(port=1, address=device_address)

    device = ssd1306(serial, rotate=0)

    with canvas(device) as draw:
        draw.rectangle(device.bounding_box, outline="white", fill="black")
        draw.text(coor, message, fill="white")
    sleep(duration)

def main():
    oled_address = 0x3c
    message = "Hello"
    center_coor = (30, 20)
    display_text(oled_address, message, center_coor, 10)
    
if __name__ == "__main__":
    main()
