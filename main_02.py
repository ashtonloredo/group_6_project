from oled_screen.oled import display_text
from led.led import Led
import RPi.GPIO as GPIO
from time import sleep, time
from gpiozero import Button

green_led = Led(22)
yellow_led = Led(21)
red_led = Led(20)
reset_button = 17
init_button = 12

oled_address = 0x3c
center_coor = (30, 20)
DEBUG = False
SETTLE_TIME = 2
CALIBRATIONS = 5
CALIBRATION_DELAY = 1
TRIGGER_TIME = 0.00001
SPEED_OF_SOUND = 343
TIMEOUT = 0.06

TRIG = 18
ECHO = 27

GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)
GPIO.setup(reset_button, GPIO.IN)
GPIO.setup(init_button, GPIO.IN)

def wait_for_pin(pin, state, timeout):

    start_wait = time()
    while GPIO.input(pin) != state:
        if time() - start_wait > timeout:
            return False
    return True

def get_distance():

    GPIO.output(TRIG, GPIO.HIGH)
    sleep(TRIGGER_TIME)
    GPIO.output(TRIG, GPIO.LOW)

    # Wait for ECHO to become HIGH.
    if not wait_for_pin(ECHO, GPIO.HIGH, TIMEOUT):
        raise RuntimeError("Timed out waiting for ECHO to go HIGH.")

    start_time = time()

    # Wait for ECHO to become LOW.
    if not wait_for_pin(ECHO, GPIO.LOW, TIMEOUT):
        raise RuntimeError("Timed out waiting for ECHO to go LOW.")

    end_time = time()

    duration = end_time - start_time

    distance = (duration * SPEED_OF_SOUND * 100) / 2

    return distance

def calibrate():

    print("Calibrating...")
    print("Place the sensor a measured distance away from an object.")

    known_distance = 20.0

    print("Getting calibration measurements...")

    distance_total = 0

    for i in range(CALIBRATIONS):
        distance = get_distance()
        distance_total += distance
        
        if DEBUG:
            print(f"Measurement {i + 1}: {distance:.2f} cm")
        
        sleep(CALIBRATION_DELAY)
    
    distance_avg = distance_total / CALIBRATIONS
    correction_factor = known_distance / distance_avg

    if DEBUG:
        print(f"Average reading: {distance_avg:.2f} cm")
        print(f"Correction factor: {correction_factor:.4f}")
    print("Calibration complete.\n")
    return correction_factor    

def main():
    global distance
    print(f"Waiting for sensor to settle ({SETTLE_TIME}s)...")
    
    counter = 0
    count_of_resets = 0
    GPIO.output(TRIG, GPIO.LOW)

    sleep(SETTLE_TIME)

    correction_factor = calibrate()

    input("Press Enter to begin measuring...")
    print("Getting measurements:")

    green_led.turn_off()
    yellow_led.turn_off()
    red_led.turn_off()
    
    while True:
        print("Measuring...")
        distance = get_distance() * correction_factor
        distance = round(distance, 2)
        print(f"Distance: {distance}")
        print(f"Counter: {counter}")
        green_led.turn_off()
        yellow_led.turn_off()
        red_led.turn_off()
        if distance < 10:
            counter += 1
            green_led.turn_on()            
            sleep(1)
            message = "Eating Zone!"
            print(message)

        elif distance < 15:
            yellow_led.turn_on()
            sleep(1)
            message = "Pet Entering."
            print(message)
        
        else:
            red_led.turn_on()
            sleep(1)
            message = "Too Far to Eat!\n"
            print(message)
        
        if GPIO.input(reset_button) == GPIO.LOW:
            print("\nButton is pressed\n")
            counter = 0
            count_of_resets += 1
        if GPIO.input(init_button) == GPIO.LOW:
            print(f"\nCount of resets: {count_of_resets}\n")



#display_text(oled_address, message, center_coor, 2)
        
if __name__ == "__main__":
    main()
