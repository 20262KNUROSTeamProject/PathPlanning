import rclpy
from rclpy.node import Node
from nav2_msgs.srv import SaveMap
from pathlib import Path

map_dir = Path(__file__).parent.parent / 'map'

class SaveMapClient(Node):
    def __init__(self):
        super().__init__('save_map_client')
        self.client = self.create_client(SaveMap, '/map_saver/save_map')

    def send_request(self):
        request = SaveMap.Request()

        request.map_topic = 'map'
        request.map_url = '/home/ehrms/ros_project/20262KNUSem/src/path_planning/map/map'
        request.image_format = 'pgm'
        request.map_mode = 'trinary'
        request.free_thresh = 0.25
        request.occupied_thresh = 0.65

        self.get_logger().info('Waiting for map saver service...')

        if not self.client.wait_for_service(timeout_sec=5.0):
            self.get_logger().info('Map saver service not avaliable')
            return None

        self.get_logger().info('Requesting map save...')
        future = self.client.call_async(request)
        return future

def main(args=None):
    rclpy.init(args=args)

    save_map_client = SaveMapClient()
    future = save_map_client.send_request()
    if future is None:
        save_map_client.get_logger().error(
            'Cannot send request. Service unavailable.'
        )
        return

    rclpy.spin_until_future_complete(save_map_client, future)

    if future.result():
        save_map_client.get_logger().info('Service call completed')
    else:
        save_map_client.get_logger().info('Service call failed')

    save_map_client.destroy_node()
    rclpy.shutdown()
