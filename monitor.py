#!/usr/bin/python3

import logging
import asyncio
import random
import datetime
import json
from datetime import datetime
from aiocoap import *

logging.basicConfig(level=logging.INFO)

class Monitor:
  def __init__(self, id, context):
    self.id = id
    self.min_captured_temp = 0
    self.max_captured_temp = 0
    self.turn_on_time = 0
    self.turn_off_time = 0
    self.temp_changes = 0
    self.is_on = False
    self.context = context
  
  def turn_on(self):
    self.is_on = True
    print("Monitoring turned on")

  def turn_off(self):
    self.is_on = False
    print("\tFinal results:")
    print(f'Mininal tempretature', self.min_captured_temp)
    print(f'Maximum tempretature', self.max_captured_temp)
    print(f'Thermostat activated tempetature change:', self.temp_changes, 'times')
    
    turn_on_day = self.turn_on_time[1].replace('b','').replace("'","")
    turn_off_day = self.turn_off_time[1].replace('b','').replace("'","")
    turn_on_hour = self.turn_on_time[2].replace("'","")
    turn_off_hour = self.turn_off_time[2].replace("'","")
    
    turn_on_time = turn_on_day + " " + turn_on_hour
    turn_off_time = turn_off_day + " " + turn_off_hour
    print("TIME:", turn_on_time, "TYPE:", type(turn_on_time)) 
    
    fmt = "%Y-%m-%d %H:%M"
    start_dt = datetime.strptime(turn_on_time, fmt)
    end_dt = datetime.strptime(turn_off_time, fmt)
    duration = end_dt - start_dt
    
    print(f'Thermostat turned on at:', turn_on_time)
    print(f'Thermostat turned off at:', turn_off_time)
    print(f'Duration of thermostat work in seconds:', duration.total_seconds())
    print("Monitoring turned off")

  async def launch(self):
    print("Start simulation")
    request = Message(code=GET, uri='coap://192.168.1.1/other/device', observe=0)
    response = self.context.request(request)
    content = await response.response
    first_message = content.payload.decode()
    print(first_message)
    device_data = json.loads(first_message)
    self.min_captured_temp = device_data["temp"]
    self.max_captured_temp = self.min_captured_temp
    self.turn_on_time = device_data["turn_on_time"]
    async for r in response.observation:
        device_data = json.loads(r.payload.decode())
        temp = device_data["temp"]
        if temp < self.min_captured_temp:
            self.min_captured_temp = temp
        if temp > self.max_captured_temp:
            self.max_captured_temp = temp
        self.temp_changes = device_data["temp_change_activated"]
        turn_off_time = device_data["turn_off_time"]
        if turn_off_time != 0:
            self.turn_off_time = turn_off_time
        print("Server update:", device_data)

    
async def main():
  context = await Context.create_client_context()
  monitor = Monitor(id=1, context=context)
  monitor.turn_on()
  try:
    await monitor.launch()
  except (KeyboardInterrupt, asyncio.CancelledError):
    monitor.turn_off()

if __name__ == "__main__":
    asyncio.run(main())

