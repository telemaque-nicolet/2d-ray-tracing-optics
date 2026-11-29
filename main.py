# -*- coding: utf-8 -*-
"""
Created on Sat Nov 28 13:00:37 2026

@author: telem
"""

import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
import optics
import plot
import numpy as np


#----------------------------------------------------------------------------------------------------------------------------

plt.style.use("dark_background")

spectrum = [(0.65, "#ff4d4d"),(0.55, "#4dff88"),(0.45, "#4da6ff"),] # defines the spectrum

lens1 = optics.ThickLens(vertex_x=-3.5, thickness=1.5, r1=8.0, r2=-8.0, aperture=5.0, n=1.5, cauchy_b=0.02)

lens2 = optics.ThickLens(vertex_x=4.5,  thickness=1.2, r1=6.0, r2=-6.0, aperture=5.0, n=1.5, cauchy_b=0.02)

system = optics.OpticalSystem([lens1, lens2])

active_lens = lens1

source_pos = None # none = parallel beam ; [x, y] = point source

dragged_lens = None # no lens is currently being dragged

fig, ax = plot.setup_scene(x_lim=(-10, 14), y_lim=(-5, 5))

#----------------------------------------------------------------------------------------------------------------------------

def redraw():
    
    ax.clear()  # erases the former drawing

# draws the canvas

    ax.axhline(0, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)
    ax.set_aspect("equal")
    ax.set_xlim(-10, 14)
    ax.set_ylim(-5, 5)
    ax.grid(True, alpha=0.2)
    ax.set_xlabel("Position x (cm)")
    ax.set_ylabel("Position y (cm)")

    rays = [] # lists where the rays will be stored
    
    for wl, col in spectrum:
        
        if source_pos is None: # i.e. if no source is created
            
            rays += optics.create_parallel_beam(x_start=-8, y_min=-2.2, y_max=2.2, num_rays=7, wavelength=wl, color=col) # a parallel beam is displayed
            
        else: # i.e. if a source is created
            
            rays += optics.create_point_source(source_pos, angle_min_deg=-25, angle_max_deg=25, num_rays=7, wavelength=wl, color=col) # a point source is displayed
        
    if source_pos is not None:
        ax.plot(source_pos[0], source_pos[1], "wo", markersize=5) # puts a white dot on the source

    for ray in rays:
        system.trace_ray(ray)

    for l in system.lenses: # checks every lens
    
        border = "lightgray" if l is active_lens else "#45565B" # i.e. if the lens is the one selected, activate the outline else don't
        plot.draw_lens(ax, l, color=border)

    plot.draw_rays(ax, rays)

    ax.set_title("left click to slide the lens | right click to create a source")
    
# calculations for the active lens

    f_green = active_lens.focal_length(0.55)
    f_red   = active_lens.focal_length(0.65)
    f_blue  = active_lens.focal_length(0.45)

    if any(np.isinf([f_green, f_red, f_blue])): # i.e. if any f is infinite
    
        info_text = "active lens :\nf' = ∞ (n = 1)"
        
    else:
        delta_f = f_red - f_blue
        info_text = f"active lens :\nf' (green) = {f_green:+.2f} cm\nΔf' (R-B) = {delta_f:+.2f} cm"

    ax.text(0.02, 0.96, info_text,transform=ax.transAxes,verticalalignment="top",fontsize=9,bbox=dict(boxstyle="round", facecolor="#1a1a1a", alpha=0.85, edgecolor="gray"),)
    
    fig.canvas.draw_idle()
    
#----------------------------------------------------------------------------------------------------------------------------

def sync_sliders(lens): # sets the sliders at the parameters of the lens selected
    
    pairs = [(s_n, lens.n),(s_r1, abs(lens.r1)),(s_r2, abs(lens.r2)),(s_e, lens.thickness),(s_b, lens.cauchy_b),] # assigns to each slider its parameter
    
    for s, val in pairs:
        s.eventson = False  # temporarily shuts the event to prevent the erasure of the new selected lens' parameters
        s.set_val(val)
        s.eventson = True # reactivates the event

#----------------------------------------------------------------------------------------------------------------------------

def on_press(event):
    
    global dragged_lens, active_lens, source_pos
    
    if event.inaxes != ax:  # ignore clicks outside the canvas
        return

    if event.button == 1: # i.e. if there is a left click
    
        for l in system.lenses: # checks every lenses
            
            in_x = l.vertex_x <= event.xdata <= l.vertex_x + l.thickness # checks if the click is on the lens (on x)
            in_y = abs(event.ydata) <= l.aperture / 2 # checks if the click is on the lens (on y)
            
            if in_x and in_y: # i.e. if the click is on the lens
                dragged_lens = l # the lens currently tested is the one being dragged
                active_lens = l # the lens currently tested is the one selected
                sync_sliders(active_lens) # sets sliders to this lens values
                redraw()
                break

    elif event.button == 3: # i.e. if there is a right click
    
        source_pos = [event.xdata, event.ydata] # create a source located at the right click coordinates
        
        redraw()

#----------------------------------------------------------------------------------------------------------------------------

def on_motion(event):

    if dragged_lens is None or event.inaxes != ax: # cancels the move if we aren't holding the click or if the cursor leaves the canvas
        
        return

    dragged_lens.move_to(event.xdata - dragged_lens.thickness / 2) # places the center of the lens to the cursor's x coordinates 
    
    redraw()

#----------------------------------------------------------------------------------------------------------------------------

def on_release(event):
    
    global dragged_lens # sets all the "dragging" to False
    
    dragged_lens = None
    
#----------------------------------------------------------------------------------------------------------------------------

fig.canvas.mpl_connect("button_press_event", on_press)
fig.canvas.mpl_connect("motion_notify_event", on_motion)
fig.canvas.mpl_connect("button_release_event", on_release)

#----------------------------------------------------------------------------------------------------------------------------

plt.subplots_adjust(bottom=0.44)  # adds x% of the height at the bottom

# creates rectangular spaces [left, bottom, width, height]

ax_n  = plt.axes([0.20, 0.24, 0.65, 0.03])
ax_r1 = plt.axes([0.20, 0.19, 0.65, 0.03])
ax_r2 = plt.axes([0.20, 0.14, 0.65, 0.03])
ax_e  = plt.axes([0.20, 0.09, 0.65, 0.03])
ax_b  = plt.axes([0.20, 0.04, 0.65, 0.03])

# creates sliders (space, label, min, max, initial value)

s_n  = Slider(ax_n, "Index n", 1.0, 2.5, valinit=active_lens.n)
s_r1 = Slider(ax_r1, "|R1| (cm)", 3.5, 25.0, valinit=abs(active_lens.r1))
s_r2 = Slider(ax_r2, "|R2| (cm)", 3.5, 25.0, valinit=abs(active_lens.r2))
s_e  = Slider(ax_e, "Thickness e", 0.5, 4.0, valinit=active_lens.thickness)
s_b = Slider(ax_b, "Dispersion B", 0.0, 0.08, valinit=active_lens.cauchy_b)

#----------------------------------------------------------------------------------------------------------------------------

def on_slider_change(val):
    
    r1_signed = np.sign(active_lens.r1) * s_r1.val # restores the original sign
    r2_signed = np.sign(active_lens.r2) * s_r2.val # restores the original sign
    
    active_lens.update_params(n=s_n.val, r1=r1_signed, r2=r2_signed, thickness=s_e.val, cauchy_b=s_b.val) # updates the parameters of the active lens
    
    redraw()
    
#----------------------------------------------------------------------------------------------------------------------------

s_n.on_changed(on_slider_change)
s_r1.on_changed(on_slider_change)
s_r2.on_changed(on_slider_change)
s_e.on_changed(on_slider_change)
s_b.on_changed(on_slider_change)

#----------------------------------------------------------------------------------------------------------------------------

# creates buttons

ax_btn_reset = plt.axes([0.20, 0.30, 0.18, 0.04])
ax_btn_type  = plt.axes([0.42, 0.30, 0.21, 0.04])
ax_btn_count = plt.axes([0.67, 0.30, 0.18, 0.04])

btn_reset = Button(ax_btn_reset, "reset source", color="#262626", hovercolor="#404040")
btn_type  = Button(ax_btn_type,  "conv / div", color="#262626", hovercolor="#404040")
btn_count = Button(ax_btn_count, "add / remove a 2nd lens", color="#262626", hovercolor="#404040")


def on_reset(event): # defines the reset button
    global source_pos
    source_pos = None # disables the point source -> goes back to parallel beam
    redraw()


def on_toggle_type(event): # defines the conv/div option
    
    active_lens.update_params(r1=-active_lens.r1, r2=-active_lens.r2) # reverses the r1 and r2 signs
    redraw()


def on_toggle_count(event): # defines the add/remove option
    
    global active_lens
    if len(system.lenses) == 2: # i.e. if there are two lenses
        system.lenses = [lens1] # redefines the system as a system of one lens
        active_lens = lens1 # switches the active lens to the remaining one
        sync_sliders(active_lens) # sets sliders to the remaining lens' parameters
    
    else: # i.e. if there is only one lens
    
        system.lenses = [lens1, lens2] # redefines the system as a system of two lenses
    redraw()


btn_reset.on_clicked(on_reset)
btn_type.on_clicked(on_toggle_type)
btn_count.on_clicked(on_toggle_count)

#----------------------------------------------------------------------------------------------------------------------------

redraw()
plt.show()