import streamlit as st
    import numpy as np
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d import Axes3D
    from matplotlib import animation
    from io import BytesIO
    import base64
    
    def generate_miss_gif(flip_left=False):
        duration = 3.0
        fps = 30
        num_frames = int(duration * fps)
        x_start, x_end, y_offset, z_peak = 2.0, 0.0, 1.0, 1.5
        t = np.linspace(0, 1, num_frames)
        z = 4 * z_peak * t * (1 - t)
        x = x_start * (1 - t) + x_end * t
        y = y_offset * t
        if flip_left: y = -y
        player_x, player_y, player_z = x_start + 0.5, 0.0, 0.0
        fig = plt.figure(figsize=(6, 4))
        ax = fig.add_subplot(111, projection='3d')
        ax.set_xlim3d(-1, x_start + 1)
        ax.set_ylim3d(-2, 2)
        ax.set_zlim3d(0, z_peak + 0.5)
        ax.set_title("AI Sim: High Miss – Data-Driven Only")
        ax.plot([0, 0], [-1, 1], [0, 0], color='white')
        ax.plot([0, 0], [-1, -1], [0, 2.44], color='white')
        ax.plot([0, 0], [1, 1], [0, 2.44], color='white')
        ax.plot([0, 0], [-1, 1], [2.44, 2.44], color='white')
        player_scat = ax.scatter([], [], [], color='blue', s=100)
        ball_scat = ax.scatter([], [], [], color='red', s=50)
        trail_line, = ax.plot([], [], [], color='red', linewidth=2, alpha=0.5)
        def update(frame):
            px = player_x - 0.5
            player_scat._offsets3d = ([px], [player_y], [player_z])
            ball_scat._offsets3d = ([x[frame]], [y[frame]], [z[frame]])
            trail_line.set_data_3d(x[:frame], y[:frame], z[:frame])
            return player_scat, ball_scat, trail_line
        ani = animation.FuncAnimation(fig, update, frames=num_frames, interval=1000/fps, blit=False)
        buf = BytesIO()
        # Explicitly include format='gif' to fix the Streamlit TypeError
        ani.save(buf, format='gif', writer='pillow', fps=fps)
        plt.close(fig)
        buf.seek(0)
        return buf.getvalue()
    
    st.title("FPL Scout: AI-Simulated Miss")
    flip_left = st.checkbox("Flip left", value=False)
    if st.button("Replay Miss") or 'gif' not in st.session_state:
        st.session_state['gif'] = generate_miss_gif(flip_left)
    gif_base64 = base64.b64encode(st.session_state['gif']).decode('utf-8')
    st.markdown(f"<img src='data:image/gif;base64,{gif_base64}' style='width:100%;' />", unsafe_allow_html=True)
    
