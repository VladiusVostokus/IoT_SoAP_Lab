#!/usr/bin/python3

import logging
import asyncio
import random
import datetime
from aiocoap import *

logging.basicConfig(level=logging.INFO)

class Device: 
  def __init__(self, id, start_temp, delta_temp, context):
    self.id = id
    self.cur_temp = start_temp
    self.setted_temp = start_temp
    self.delta_temp = delta_temp
    self.max_temp = start_temp + 3
    self.min_temp = start_temp - 3
    self.is_on = False
    self.context = context

  async def turn_on(self):
    self.is_on = True
    turn_on_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M").encode("ascii")
    print(turn_on_time)
    payload = f'turn_on_time {turn_on_time}'
    request = Message(code=POST, payload=payload.encode('utf-8'), uri="coap://192.168.1.1/other/device")
    print("Devise turned on")
    response = await self.context.request(request).response
    print('Result: %s\n%r' % (response.code, response.payload))
    

  async def turn_off(self):
    self.is_on = False
    turn_off_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M").encode("ascii")
    payload = f'turn_off_time {turn_off_time}'
    request = Message(code=POST, payload=payload.encode('utf-8'), uri="coap://192.168.1.1/other/device")
    print("Device turned off")
    response = await self.context.request(request).response
    print('Result: %s\n%r' % (response.code, response.payload))

  def set_temp(self, temp):
    self.setted_temp = temp
    self.max_temp = temp + 3
    self.min_temp = temp - 3
    print("Set temperatur to", temp)
  
  async def change_temp(self):
    delta = random.randint(-self.delta_temp, self.delta_temp)
    self.cur_temp += delta
    print("Change current temrerature to", self.cur_temp)
    payload = f'temp {self.cur_temp}'
    request = Message(code=POST, payload=payload.encode('utf-8'), uri="coap://192.168.1.1/other/device")
    response = await self.context.request(request).response
    if self.cur_temp > self.max_temp or self.cur_temp < self.min_temp:
      self.cur_temp = self.setted_temp
      print("Current temperature beyond the limits, change to", self.setted_temp)
      payload ='temp_change_activated True'.encode('utf-8')
      request = Message(code=POST, payload=payload, uri="coap://192.168.1.1/other/device")
      response = await self.context.request(request).response
      
  async def launch(self):
    print("Start simulation")
    while(True):
      await self.change_temp()
      await asyncio.sleep(1)

async def main():
  context = await Context.create_client_context()
  thermo = Device(id=1,start_temp=20, delta_temp=1, context=context)
  await thermo.turn_on()
  try:
    await thermo.launch()
  except (KeyboardInterrupt, asyncio.CancelledError):
    await thermo.turn_off()

if __name__ == "__main__":
    asyncio.run(main())

    
