import cv2
import numpy as np
from picamera2 import Picamera2
import RPi.GPIO as GPIO
import time

ENA = 17
IN1 = 27
IN2 = 22
ENB = 25
IN3 = 23
IN4 = 24

GPIO.setmode(GPIO.BCM)
GPIO.setup([IN1, IN2, ENA, IN3, IN4, ENB], GPIO.OUT)

pwm_a = GPIO.PWM(ENA, 100)
pwm_b = GPIO.PWM(ENB, 100)
pwm_a.start(0)
pwm_b.start(0)

def stop():
    GPIO.output([IN1, IN2, IN3, IN4], GPIO.LOW)
    pwm_a.ChangeDutyCycle(0)
    pwm_b.ChangeDutyCycle(0)

def turn_left(speed=20):
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)
    pwm_a.ChangeDutyCycle(speed)
    pwm_b.ChangeDutyCycle(speed)

def turn_right(speed=20):
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    pwm_a.ChangeDutyCycle(speed)
    pwm_b.ChangeDutyCycle(speed)

def forward(speed=25):
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    pwm_a.ChangeDutyCycle(speed)
    pwm_b.ChangeDutyCycle(speed)

def backward(speed=25):
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)
    pwm_a.ChangeDutyCycle(speed)
    pwm_b.ChangeDutyCycle(speed)

picam2 = Picamera2()
preview_config = picam2.create_preview_configuration(main={"format": "RGB888", "size": (640, 360)},raw={"size": (2304, 1296)})
picam2.configure(preview_config)
picam2.set_controls({"ScalerCrop": picam2.camera_properties["ScalerCropMaximum"]})
picam2.start()

x_medium = 0
center_x = 640 // 2
tolerance = 40

CLOSE = 20000
FAR = 4000

while True:
    frame = picam2.capture_array()
    hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    low_red = np.array([161, 155, 84])
    high_red = np.array([179, 255, 255])
    red_mask = cv2.inRange(hsv_frame, low_red, high_red)

    contours, _ = cv2.findContours(red_mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=lambda x: cv2.contourArea(x), reverse=True)

    if contours:
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            x_medium = int((x + x + w) / 2)
            area = w * h
            print(area)

            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            break

        cv2.line(frame, (x_medium, 0), (x_medium, 360), (0, 255, 0), 2)
        cv2.line(frame, (center_x, 0), (center_x, 360), (255, 0, 0), 2)

        if area < FAR:
            forward(25)
        elif area > CLOSE:
            backward(25)
        else:
            if x_medium < center_x - tolerance:
                turn_left()
            elif x_medium > center_x + tolerance:
                turn_right()
            else:
                stop()
    else:
        stop()

    cv2.imshow("Frame", frame)
    cv2.imshow("Mask", red_mask)

    key = cv2.waitKey(1)
    if key == 27:
        break

stop()
cv2.destroyAllWindows()
picam2.stop()
GPIO.cleanup()
