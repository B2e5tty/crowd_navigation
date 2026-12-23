#!/usr/bin/env python3
import random

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node

# Must match the model names in crowd.world
CONES = [f'cone_{i}' for i in range(1, 7)]


class ConeMover(Node):
    def __init__(self):
        super().__init__('cone_mover')
        self.pubs = {name: self.create_publisher(Twist, f'/model/{name}/cmd_vel', 10)
                     for name in CONES}
        # For each cone: velocity, leg duration, time of next change, returning?
        self.state = {name: [Twist(), 0.0, 0.0, True] for name in CONES}
        self.create_timer(0.1, self.update)

    def update(self):
        now = self.get_clock().now().nanoseconds / 1e9
        if now == 0.0:  # simulation clock not received yet
            return

        for name, state in self.state.items():
            vel, duration, next_change, returning = state
            if now >= next_change:
                if returning:  # start a new random leg
                    vel = Twist()
                    vel.linear.x = random.uniform(-0.3, 0.3)
                    vel.linear.y = random.uniform(-0.3, 0.3)
                    duration = random.uniform(2.0, 5.0)
                else:  # go back the way it came, so it stays near its start
                    vel.linear.x = -vel.linear.x
                    vel.linear.y = -vel.linear.y
                state[:] = [vel, duration, now + duration, not returning]
            self.pubs[name].publish(state[0])


def main():
    rclpy.init()
    node = ConeMover()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
