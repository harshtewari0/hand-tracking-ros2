import cv2
import mediapipe as mp
import rclpy

from rclpy.node import Node
from sensor_msgs.msg import JointState
from . import kinematics


class TrackingNode(Node):

    def __init__(self):

        super().__init__('tracking_node')

        self.joint_pub = self.create_publisher(
            JointState,
            '/hand_tracking/joint_states',
            10
        )

        self.get_logger().info("Tracking node started")

        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils

        # --- UPDATED CAMERA INITIALIZATION ---
        self.cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
        
        # Force MJPEG compression to bypass the WSL bandwidth limit
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        
        # Lower the resolution to keep the data stream light
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        # -------------------------------------

        if not self.cap.isOpened():
            raise RuntimeError("Could not open camera")

        self.hands = self.mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

        self.timer = self.create_timer(0.03, self.process_frame)

    def process_frame(self):

        success, image = self.cap.read()

        if not success:
            return

        image = cv2.flip(image, 1)

        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        results = self.hands.process(image_rgb)

        if results.multi_hand_landmarks and results.multi_handedness:

            for hand_landmarks, handedness in zip(
                    results.multi_hand_landmarks,
                    results.multi_handedness):

                if handedness.classification[0].label == "Left":

                    self.mp_drawing.draw_landmarks(
                        image,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS
                    )

                    leap_angles = kinematics.get_leap_state(hand_landmarks)

                    msg = JointState()

                    msg.header.stamp = self.get_clock().now().to_msg()

                    msg.name = [
                        "index_mcp",
                        "index_pip",
                        "index_dip",

                        "middle_mcp",
                        "middle_pip",
                        "middle_dip",

                        "ring_mcp",
                        "ring_pip",
                        "ring_dip",

                        "thumb_base",
                        "thumb_pip",
                        "thumb_dip"
                    ]

                    msg.position = [
                        float(leap_angles['index']['mcp']),
                        float(leap_angles['index']['pip']),
                        float(leap_angles['index']['dip']),

                        float(leap_angles['middle']['mcp']),
                        float(leap_angles['middle']['pip']),
                        float(leap_angles['middle']['dip']),

                        float(leap_angles['ring']['mcp']),
                        float(leap_angles['ring']['pip']),
                        float(leap_angles['ring']['dip']),

                        float(leap_angles['thumb']['base']),
                        float(leap_angles['thumb']['pip']),
                        float(leap_angles['thumb']['dip'])
                    ]

                    self.joint_pub.publish(msg)

        cv2.imshow("Hand Tracker", image)

        if cv2.waitKey(5) & 0xFF == 27:
            rclpy.shutdown()

    def destroy_node(self):

        if self.cap is not None:
            self.cap.release()

        cv2.destroyAllWindows()

        if self.hands is not None:
            self.hands.close()

        super().destroy_node()


def main(args=None):

    rclpy.init(args=args)

    node = TrackingNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:

        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()