
from RPLCD.i2c import CharLCD
from time import sleep

lcd = None

try:
    lcd = CharLCD(
        i2c_expander='PCF8574',
        address=0x3F,
        port=1,
        cols=16,
        rows=2,
        charmap='A00',
        auto_linebreaks=True
    )

    lcd.clear()
    lcd.write_string("PiPilot Ready!")
    
    lcd.cursor_pos = (1, 0)
    lcd.write_string("LCD I2C OK")

    print("LCD fonctionne correctement !")
    sleep(10)

except Exception as e:
    print("Erreur LCD :", e)

finally:
    if lcd:
        lcd.clear()
        lcd.close()

