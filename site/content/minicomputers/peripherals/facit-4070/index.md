# The Facit 4070 paper tape punch

This is a very nice paper tape punch!

![The paper punch from above.](facit-top-1.png)

The interface to the computer is a DB25 connector with a set of control and bit signals. A Dutch enthousiast, F.J. Kraan, has made a converter to RS232 for it [which can be found here](https://electrickery.nl/digaud/arduino/serialInterfaceDTL_PaperTapePunch/). I got a copy and it works wonders!

A video of how it punches the tape [can be found here](punching.mp4).


## punchtape.py 

A simple Python program to write the tape [can be found here](punchtape.py). Use as follows:

```
usage: punchtape.py [-h] [--baud BAUD] [--leader LEADER] [--trailer TRAILER] [--chunk CHUNK] [--dtr] [--rts] [--dry-run] [-q] port image

Send a paper tape image out a serial port, with null leader/trailer.

positional arguments:
  port               serial device, e.g. /dev/ttyUSB0 (ignored with --dry-run)
  image              tape image file

options:
  -h, --help         show this help message and exit
  --baud BAUD        bit rate (default 600)
  --leader LEADER    null frames before the image (default 80 = 120 octal)
  --trailer TRAILER  null frames after the image (default 80)
  --chunk CHUNK      write chunk size in frames; default is 1 second's worth
  --dtr              assert DTR
  --rts              assert RTS
  --dry-run          write the padded stream to stdout instead of the port
  -q, --quiet        no progress output
```

On Linux, the device is usually /dev/ttyUSBx (when using a USB to serial cable), or /dev/ttyS0 if your old machine has an actual serial port.

## More images

![The type label and serial number](facit-label.png)

![From the side](facit-side.png)
