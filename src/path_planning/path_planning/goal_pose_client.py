import rclpy
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from pathlib import Path

import math

bringup_path = Path(__file__).parent.parent
bt_path = bringup_path / "config" / "navigate_to_pose_w_replanning_and_recovery.xml"

class GoalPoseClient(Node):

    def __init__(self):
        super().__init__('nav2_action_client')

        self.action_client = ActionClient(
            self,
            NavigateToPose,
            'navigate_to_pose'
        )

        self.goal_handle = None

    def send_goal(self, x, y, yaw):

        goal_msg = NavigateToPose.Goal()

        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.header.stamp = (
            self.get_clock().now().to_msg()
        )

        goal_msg.pose.pose.position.x = x
        goal_msg.pose.pose.position.y = y

        # Yaw -> Quaternion
        goal_msg.pose.pose.orientation.z = math.sin(yaw / 2)
        goal_msg.pose.pose.orientation.w = math.cos(yaw / 2)

        self.get_logger().info('Waiting for Nav2 server...')

        if not self.action_client.wait_for_server(
            timeout_sec=5.0
        ):
            self.get_logger().error('Nav2 server unavailable')
            return

        self.send_future = self.action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )

        self.send_future.add_done_callback(
            self.goal_response_callback
        )

    def feedback_callback(self, feedback_msg):

        feedback = feedback_msg.feedback

        self.get_logger().info(
            f'Distance remaining: '
            f'{feedback.distance_remaining:.2f} m'
        )

    def goal_response_callback(self, future):

        self.goal_handle = future.result()

        if not self.goal_handle.accepted:
            self.get_logger().warning('Goal rejected')
            return

        self.get_logger().info('Goal accepted')

        self.result_future = self.goal_handle.get_result_async()

        self.result_future.add_done_callback(
            self.get_result_callback
        )

    def get_result_callback(self, future):

        response = future.result()

        self.get_logger().info(
            f'Navigation finished. Status: {response.status}'
        )

        self.goal_handle = None


def main(args=None):

    rclpy.init(args=args)

    node = GoalPoseClient()

    try:
        while rclpy.ok():

            print('\n========== Nav2 Goal Input ==========')

            try:
                x = float(input('X coordinate: '))
                y = float(input('Y coordinate: '))
                yaw = float(input('Yaw (degrees): '))

            except ValueError:
                print('Invalid input. Please enter numbers.')
                continue

            if yaw < -360 or yaw > 360:
                print('Yaw must be between -360 and 360.')
                continue

            yaw = math.radians(yaw)

            node.send_goal(x, y, yaw)

            # Action 응답 및 Feedback 처리
            while rclpy.ok():
                rclpy.spin_once(node, timeout_sec=0.1)

                if node.goal_handle is None:
                    # Goal이 아직 수락되지 않았을 수 있으므로
                    # 결과 Future도 확인해야 함
                    if (
                        hasattr(node, 'result_future')
                        and node.result_future.done()
                    ):
                        break

                elif (
                    hasattr(node, 'result_future')
                    and node.result_future.done()
                ):
                    break

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()