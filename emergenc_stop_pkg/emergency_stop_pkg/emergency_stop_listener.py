#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from controller_manager_msgs.srv import SwitchController
from builtin_interfaces.msg import Duration

class EmergencyStopListener(Node):
    def __init__(self):
        super().__init__('emergency_stop_listener')

        self.subscription = self.create_subscription(
            Bool,
            '/emergency_stop',
            self.emergency_stop_callback,
            10)

        self.switch_client = self.create_client(
            SwitchController, '/controller_manager/switch_controller')

        while not self.switch_client.wait_for_service(timeout_sec=1.0):
            if not rclpy.ok():
                self.get_logger().error('Interrupted while waiting for service!')
                return
            self.get_logger().info('Waiting for /controller_manager/switch_controller service...')

        self.get_logger().info('Emergency stop listener ready!')

    def emergency_stop_callback(self, msg):
        if not msg.data:
            return  # ignore False/off messages

        self.get_logger().warn('EMERGENCY STOP RECEIVED – DEACTIVATING ALL MOTION CONTROLLERS!')

        req = SwitchController.Request()
        req.activate_controllers = []
        req.deactivate_controllers = ['joint_position_example_controller','joint_trajectory_controller']
        req.strictness = SwitchController.Request.BEST_EFFORT
        req.timeout = Duration(sec=2, nanosec=0)

        self.switch_client.call_async(req)
        self.get_logger().warn('Stop command sent!')

def main(args=None):
    rclpy.init(args=args)
    node = EmergencyStopListener()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()