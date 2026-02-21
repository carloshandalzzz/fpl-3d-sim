import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
from matplotlib import animation
from io import BytesIO
import base64


def generate_miss_gif(flip_left: bool = False) -> bytes:
    """Generate an animated GIF of a high, wide miss.

    Args:
        flip_left (bool): If True, mirror the trajectory across the y-axis.

    Returns:
        bytes: GIF image bytes representing the animation.
    """
    # Parameters for the shot
    duration = 3.0  # seconds
    fps = 30  # frames per second
    num_frames = int(duration * fps)

    # Trajectory definitions (in yards/meters)
    x_start = 2.0  # 2 yards out from goal line
    x_end = 0.0  # goal line at x=0
    y_offset = 1.0  # miss wide right by 1 yard
    z_peak = 1.5  # peak height in meters

    # Create time vector
    t = np.linspace(0, 1, num_frames)
    # Simple parabolic trajectory for height (z)
    z = 4 * z_peak * t * (1 - t)
    # Linear in x (toward goal)
    x = x_start * (1 - t) + x_end * t
    # Lateral deviation in y
    y = y_offset * t
    if flip_left:
        y = -y

    # Player (blue) starting position slightly behind ball
    player_x = x_start + 0.5
    player_y = 0.0
    player_z = 0.0

    # Prepare figure and axis
    fig = plt.figure(figsize=(6, 4))
    ax = fig.add_subplot(111, projection='3d')

    # Set axis limits
    ax.set_xlim3d(-1, x_start + 1)
    ax.set_ylim3d(-2, 2)
    ax.set_zlim3d(0, z_peak + 0.5)

    # Labels and title
    ax.set_xlabel('X (yards)')
    ax.set_ylabel('Y (yards)')
    ax.set_zlabel('Z (meters)')
    ax.set_title("AI Sim: High Miss – Data-Driven Only")

    # Draw a simple goal (white lines)
    goal_width = 2.0  # total width (from -1 to +1 yard)
    goal_height = 2.44  # standard goal height (approx in meters)
    goal_depth = 0.5  # how far back the net goes

    # Front posts
    ax.plot([x_end, x_end], [-goal_width / 2, -goal_width / 2], [0, goal_height], color='white')
    ax.plot([x_end, x_end], [goal_width / 2, goal_width / 2], [0, goal_height], color='white')
    ax.plot([x_end, x_end], [-goal_width / 2, goal_width / 2], [0, 0], color='white')
    ax.plot([x_end, x_end], [-goal_width / 2, goal_width / 2], [goal_height, goal_height], color='white')
    # Back posts
    ax.plot([x_end - goal_depth, x_end - goal_depth], [-goal_width / 2, -goal_width / 2], [0, goal_height], color='white')
    ax.plot([x_end - goal_depth, x_end - goal_depth], [goal_width / 2, goal_width / 2], [0, goal_height], color='white')
    ax.plot([x_end, x_end - goal_depth], [-goal_width / 2, -goal_width / 2], [0, 0], color='white')
    ax.plot([x_end, x_end - goal_depth], [goal_width / 2, goal_width / 2], [0, 0], color='white')
    ax.plot([x_end, x_end - goal_depth], [-goal_width / 2, -goal_width / 2], [goal_height, goal_height], color='white')
    ax.plot([x_end, x_end - goal_depth], [goal_width / 2, goal_width / 2], [goal_height, goal_height], color='white')
    ax.plot([x_end - goal_depth, x_end - goal_depth], [-goal_width / 2, goal_width / 2], [0, 0], color='white')
    ax.plot([x_end - goal_depth, x_end - goal_depth], [-goal_width / 2, goal_width / 2], [goal_height, goal_height], color='white')

    # Initialize scatter objects for player and ball
    player_scat = ax.scatter([], [], [], color='blue', s=100)  # player as a blue sphere
    ball_scat = ax.scatter([], [], [], color='red', s=50)  # ball as a red sphere
    trail_line, = ax.plot([], [], [], color='red', linewidth=2, alpha=0.5)

    # Storage for trail coordinates
    x_trail, y_trail, z_trail = [], [], []

    # Update function for animation
    def update(frame):
        # Update player: only move x for a little run-up then stop
        if frame < int(num_frames * 0.2):
            px = player_x - (frame / (num_frames * 0.2)) * 0.5
        else:
            px = player_x - 0.5
        player_scat._offsets3d = ([px], [player_y], [player_z])

        # Update ball position
        ball_scat._offsets3d = ([x[frame]], [y[frame]], [z[frame]])

        # Update trail
        x_trail.append(x[frame])
        y_trail.append(y[frame])
        z_trail.append(z[frame])
        trail_line.set_data_3d(x_trail, y_trail, z_trail)

        return player_scat, ball_scat, trail_line

    # Create animation
    ani = animation.FuncAnimation(fig, update, frames=num_frames, interval=1000 / fps, blit=True)

    # Save animation to GIF in memory
    buf = BytesIO()
    ani.save(buf, writer='pillow', fps=fps)
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def main():
    st.set_page_config(page_title="AI Simulated Miss", layout="centered")
    st.title("Fantasy Premier League Scout: AI-Simulated Miss")

    st.markdown(
        """
        This demo shows an AI-simulated 3D miss using only abstract, publicly generated data. No real match data is used.
        """
    )

    flip_left = st.checkbox("Flip left", value=False)

    if 'gif' not in st.session_state or st.session_state.get('flip') != flip_left:
        # generate initial gif or regenerate if flip changes
        gif_bytes = generate_miss_gif(flip_left)
        st.session_state['gif'] = gif_bytes
        st.session_state['flip'] = flip_left

    # Display the animation
    gif_data = st.session_state['gif']
    gif_base64 = base64.b64encode(gif_data).decode('utf-8')
    st.markdown(f"<img src='data:image/gif;base64,{gif_base64}' alt='miss animation' style='width:100%;' />", unsafe_allow_html=True)

    # Button to replay
    if st.button("Replay Miss"):
        gif_bytes = generate_miss_gif(flip_left)
        st.session_state['gif'] = gif_bytes
        gif_base64 = base64.b64encode(gif_bytes).decode('utf-8')
        st.markdown(f"<img src='data:image/gif;base64,{gif_base64}' alt='miss animation' style='width:100%;' />", unsafe_allow_html=True)

    st.markdown(
        """
        **Setup Instructions:**
        
        1. Install dependencies:
           ```bash
           pip install streamlit numpy matplotlib pillow
           ```
        2. Save this script as `app.py` and run with Streamlit:
           ```bash
           streamlit run app.py
           ```
        
        You can deploy this app for free: push it to GitHub, then connect your repo to Streamlit Cloud or Render. Deployment typically takes about five minutes.
        """
    )


if __name__ == "__main__":
    main()
