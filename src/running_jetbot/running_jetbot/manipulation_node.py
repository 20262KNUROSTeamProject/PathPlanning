import sys
import termios
import tty
import select
import time

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile
from geometry_msgs.msg import Twist

from math import pi
RAD = pi / 180

MAX_ANGULAR_VEL = 0.5
MAX_LINEAR_VEL = 0.5
ALPHA = 0.95
ONE_NEG_ALPHA = 1 - ALPHA

class TwistPublisher(Node):

    def __init__(self):
        super().__init__('jetbot_manipulator_node')

        qos_profile = QoSProfile(depth=10)
        self.cmd_key = {
            'a':(0.0,MAX_ANGULAR_VEL),
            'w':(MAX_LINEAR_VEL,0.0),
            'd':(0.0,-MAX_ANGULAR_VEL),
            's':(-MAX_LINEAR_VEL,0.0)
        }

        self.publisher = self.create_publisher(
            Twist,
            'cmd_vel',
            qos_profile
        )

        # 현재 속도
        self.linear_velocity = 0.0
        self.angular_velocity = 0.0

        # 키보드 설정
        self.set_keyboard_to_cbreak_mode()

        # 20 Hz publish
        self.timer = self.create_timer(
            1.0 / 20.0,
            self.pub_cmd_vel
        )

    def pub_cmd_vel(self):
        self._update_vel()

        cmd = Twist()
        cmd.linear.x = self.linear_velocity
        cmd.angular.z = self.angular_velocity

        self.publisher.publish(cmd)

        self.get_logger().info(f'[INFO] lin:{self.linear_velocity}, ang:{self.angular_velocity}')

    def set_keyboard_to_cbreak_mode(self):

        self.fd = sys.stdin.fileno()

        self.old_settings = termios.tcgetattr(self.fd)

        tty.setcbreak(self.fd)

    def destroy_node(self):
    
            self._restore_keyboard_mode()
    
            super().destroy_node()

    def _restore_keyboard_mode(self):

        termios.tcsetattr(
            self.fd,
            termios.TCSADRAIN,
            self.old_settings
        )

    def _update_vel(self):

        key = sys.stdin.read(1)
        key_map = self.cmd_key.get(key, (0.0,0.0))

        # Use exponential decay for smooth drive.
        self.linear_velocity = ONE_NEG_ALPHA * self.linear_velocity + ALPHA * key_map[0]
        self.angular_velocity = ONE_NEG_ALPHA * self.angular_velocity + ALPHA * key_map[1]


def main(args=None):

    rclpy.init(args=args)

    node = TwistPublisher()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()