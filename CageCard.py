#!/usr/bin/env python3

import tkinter as tk
from tkinter import ttk,simpledialog,filedialog,messagebox
from datetime import datetime
import re
import os

class CageClockInOut:
	def __init__(self,root):
		self.root=root
		self.root.title("Cage Check-IN/OUT")
		self.root.resizable(True,True)
		
		self.buttons=[]
		self.delete_buttons=[]
		self.rows=[]
		self.names=[]
		self.buttons_visible=True
		self.delete_buttons_visible=True
		
		self.current_row_count=0
		
		self.card_to_name = {}
		self.name_to_widgets = {}
		self.buffer=""
		
		self.max_log_size = 26214400
		self.max_log_files = 7
		self.log_dir=os.path.expanduser("~/Programs/CageClock/.logs")
		os.makedirs(self.log_dir,exist_ok=True)
		
		
		#Create the window and frame to allow scrolling
		self.container=tk.Frame(self.root)
		self.container.pack(fill="both",expand=True)
		
		self.canvas=tk.Canvas(self.container)
		self.canvas.pack(side="left",fill="both",expand=True)
		
		self.scrollbar=tk.Scrollbar(self.container,orient="vertical",command=self.canvas.yview)
		
		self.canvas.configure(yscrollcommand=self.scrollbar.set)
		
		self.scrollable_frame=tk.Frame(self.canvas)
		
		self.canvas_frame=self.canvas.create_window((0,0),window=self.scrollable_frame,anchor="nw")
		
		self.scrollable_frame.bind("<Configure>",self.on_frame_configure)
		self.canvas.bind("<Configure>",self.on_canvas_configure)
		
		self.canvas.bind_all("<MouseWheel>",self.on_mousewheel)
		self.canvas.bind_all("<Button-4>",self.on_mousewheel)
		self.canvas.bind_all("<Button-5>",self.on_mousewheel)
		
		# Create shortcut to hide buttons
		self.root.bind("<Control-h>",self.toggle_buttons)
		
		# Bind key presses for RFID Input
		self.root.bind("<Key>",self.on_key_press)
		
		# Create bottom frame to house "Add Row", "Import", and "View Log" buttons
		self.bottom_frame=tk.Frame(self.root)
		self.bottom_frame.pack(side="bottom",fill="x",pady=5)
		
		#  Create the buttons
		self.add_row_button=tk.Button(self.bottom_frame,text="Add Row",command=self.add_row)
		self.import_button=tk.Button(self.bottom_frame,text="Import Names",command=self.import_names)
		self.view_log_button=tk.Button(self.bottom_frame,text="View Logs",command=self.view_log)
		
		# Pack the buttons into the frame
		self.add_row_button.pack(side="left",padx=5,pady=5)
		self.import_button.pack(side="left",padx=5,pady=5)
		self.view_log_button.pack(side="left",padx=5,pady=5)
		
		# Create size grip to re-size window
		self.sizegrip=ttk.Sizegrip(self.bottom_frame)
		self.sizegrip.pack(side="right",anchor="se")
		
	def on_frame_configure(self,event=None):
		self.canvas.configure(scrollregion=self.canvas.bbox("all"))
		
	def on_canvas_configure(self,event):
		self.canvas.itemconfig(self.canvas_frame,width=event.width)
		
	def on_mousewheel(self,event):
		if event.num == 4 or event.delta > 0:
			self.canvas.yview_scroll(-1,"units")
		elif event.num == 5 or event.delta < 0:
			self.canvas.yview_scroll(1,"units")
			
	def add_row(self):
		while True:
			new_name=simpledialog.askstring("Input","Enter a new name:",parent=self.root)
			if new_name is None:
				return
			is_valid, error_message = self.validate_name(new_name)
			if is_valid:
				break
			else:
				messagebox.showerror("Invalid Input",error_message,parent=self.root)
		
		while True:
			new_card=simpledialog.askstring("Input","Enter the card ID:",parent=self.root)
			if new_card is None:
				return
			is_valid_card,error_message_card=self.validate_card(new_card)
			if is_valid_card:
				break
			else:
				messagebox.showerror("Invalid Input", error_message_card,parent=self.root)
		
		new_card = new_card.lower()
		
		label1,label2=self.create_row(self.current_row_count,new_name)
		self.current_row_count+=1
		self.names.append(new_name)
		self.card_to_name[new_card]=new_name
		self.name_to_widgets[new_name]=(label1,label2)
		self.on_frame_configure()
		
		
	def validate_name(self,name):
		if not name:
			return False, "Name cannot be empty."
		if len(name) < 2 or len(name) > 50:
			return False, "Name must be between 2 and 50 characters."
		if not re.match(r'^[A-Za-z\s]+$',name) and not re.match(r'^[A-Za-z]+,\s*[A-Za-z]$',name):
			return False,"Name can only contain letters and spaces."
		if name in self.names:
			return False,"Name already exists."
		return True,""
		
	def validate_card(self,card_id):
		if not card_id:
			return False, "Card ID cannot be empty."
		if not card_id.isalnum():
			return False, "Card ID must be alphanumeric."
		if card_id in self.card_to_name:
			return False, "Card ID already exists."
		return True,""
		
	def import_names(self):
		file_path=filedialog.askopenfilename(filetypes=[("Text files","*.txt"),("All files","*.*")])
		if file_path:
			try:
				with open(file_path,'r') as file:
					lines=file.readlines()
				# clear existing rows
				for _ in self.rows[:]:
					self.delete_row(0)
				for line in lines:
					line = line.strip()
					if not line:
						continue
					parts = line.rsplit(maxsplit=1)
					if len(parts) != 2:
						continue
					name,card_id = parts
					v_name,m_name=self.validate_name(name)
					if not v_name:
						continue
					card_id = card_id.lower()
					v_card,m_card=self.validate_card(card_id)
					if not v_card:
						continue
					label1,label2 = self.create_row(self.current_row_count,name)
					self.current_row_count+=1
					self.names.append(name)
					self.card_to_name[card_id]  = name
					self.name_to_widgets[name] = (label1,label2)
				self.on_frame_configure()
			except Exception as e:
				print(f"Error importing names: {e}")
				self.log_scan("ERROR",f"Error importing names: {e}")
				
				
	def view_log(self):
		log_file=os.path.join(self.log_dir, "cage_log.txt")
		try:
			# Create new window
			log_window=tk.Toplevel(self.root)
			log_window.title("Cage Log")
			log_window.geometry("600x400")
			log_window.resizable(True,True)
			
			log_frame=tk.Frame(log_window)
			log_frame.pack(fill="both",expand=True)
			
			log_text=tk.Text(log_frame,wrap="word",height=20,width=60)
			log_text.pack(side="left",fill="both",expand=True,padx=5,pady=5)
			
			log_scrollbar=tk.Scrollbar(log_frame,orient="vertical",command=log_text.yview)
			log_scrollbar.pack(side="right",fill="y")
			log_text.configure(yscrollcommand=log_scrollbar.set)
			
			# Read and display the log file content
			with open(log_file,"r") as file:
				log_content=file.read()
				log_text.insert("1.0",log_content)
			log_text.config(state="disabled") # read-only
			
			close_button=tk.Button(log_window,text="Close",command=log_window.destroy)
			close_button.pack(pady=5)
		except Exception as e:
			print(f"Error opening log file: {e}")
			self.log_scan("ERROR",f"Error opening log file: {e}")
			
		
	def create_row(self,row_num,name):
		# create 1st and 2nd labels
		label1=tk.Label(self.scrollable_frame,text='',width=15,relief='solid',bg='red')
		label2=tk.Label(self.scrollable_frame,text=name,width=15,relief='solid')
		
		label1.grid(row=row_num,column=0,padx=5,pady=5)
		label2.grid(row=row_num,column=1,padx=5,pady=5)
		
		# create buttons
		button=tk.Button(self.scrollable_frame,text="Check IN/OUT",command=lambda l1=label1,l2=label2: self.change_color(l1,l2))
		delete_button=tk.Button(self.scrollable_frame,text="Delete",command=lambda: self.delete_row(row_num))
		
		button.grid(row=row_num,column=2,padx=5,pady=5)
		delete_button.grid(row=row_num,column=3,padx=5,pady=5)
		
		self.buttons.append(button)
		self.delete_buttons.append(delete_button)
		
		self.rows.append((label1,label2,button,delete_button))
		return label1,label2
		
	def rotate_log(self, log_file):
		if os.path.exists(log_file) and os.path.getsize(log_file) > self.max_log_size:
			oldest_log = f"{log_file}.{self.max_log_files}"
			if os.path.exists(oldest_log):
				os.remove(oldest_log)
			for i in range(self.max_log_files -1,  0, -1):
				current_log = f"{log_file}.{i}"
				next_log = f"{log_file}.{i+1}"
				if os.path.exists(current_log):
					os.rename(current_log,next_log)
			if os.path.exists(log_file):
				os.rename(log_file, f"{log_file}.1")
					
		
	def change_color(self,label,label2):
		# Check label color and get status of label
		bg_color=label.cget("bg")
		if bg_color == "red":
			label.config(bg="green")
			action="checked in"
		else:
			label.config(bg="red")
			action="checked out"
			
		log_file = os.path.join(self.log_dir, "cage_log.txt")
		self.rotate_log(log_file)
			
		#  Create the log entry
		timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
		name=label2.cget("text")
		log_entry=f"{name} {action} at {timestamp}\n"
		
		with open(log_file,"a") as log_file:
			log_file.write(log_entry)
			
	def toggle_buttons(self,event):
		self.buttons_visible=not hasattr(self,'buttons_visible') or not self.buttons_visible
		
		for button,delete_button in zip(self.buttons,self.delete_buttons):
			if self.buttons_visible:
				button.grid()
				delete_button.grid()
				self.add_row_button.pack(side="left",padx=5,pady=5)
				self.import_button.pack(side="left",padx=5,pady=5)
				self.view_log_button.pack(side="left",padx=5,pady=5)
			else:
				button.grid_remove()
				delete_button.grid_remove()
				self.add_row_button.pack_forget()
				self.import_button.pack_forget()
				self.view_log_button.pack_forget()
				
	def delete_row(self,row_num):
		if row_num < len(self.rows):
			label1,label2,button,delete_button=self.rows[row_num]
			name = self.names.pop(row_num)
			self.buttons.pop(row_num)
			self.delete_buttons.pop(row_num)
			self.current_row_count-=1
			
			if name in self.name_to_widgets:
				del self.name_to_widgets[name]
			for card, n in list(self.card_to_name.items()):
				if n == name:
					del self.card_to_name[card]
					break
					
			label1.destroy()
			label2.destroy()
			button.destroy()
			delete_button.destroy()
			
			for i,(label1,label2,button,delete_button) in enumerate(self.rows):
				label1.grid(row=i,column=0)
				label2.grid(row=i,column=1)
				button.grid(row=i,column=2)
				delete_button.grid(row=i,column=3)
				delete_button.config(command=lambda r=i:self.delete_row(r))
		self.on_frame_configure()
		
	def log_scan(self,status,message):
		log_file = os.path.join(self.log_dir, "rfid_scan_log.txt")
		self.rotate_log(log_file)
		
		timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
		log_entry = f"{timestamp} - {status}: {message}\n"
		with open(log_file,"a") as log_file:
			log_file.write(log_entry)
		
	def on_key_press(self,event):
		if event.char and event.char.isalnum():
			self.buffer += event.char
		elif event.keysym == 'Return':
			if self.buffer:
				card_id = self.buffer
				print(f"Scanned card ID: {card_id}")
				self.process_card(card_id)
			self.buffer =  ''
		else:
			self.buffer = ''
	
	def process_card(self,card_id):
		card_id = card_id.lower()
		name=self.card_to_name.get(card_id)
		if name:
			label1,label2 = self.name_to_widgets[name]
			self.change_color(label1,label2)
			self.log_scan("SUCCESS",f"Processed card {card_id} for {name}")
		else:
			messagebox.showwarning("Unknown Card", f"Card ID {card_id} not recognized.")
			self.log_scan("FAILURE",f"Unrecognized card {card_id}")
		
def main():
	try:
		root=tk.Tk()
		root.geometry("525x900")
		app=CageClockInOut(root)
		root.mainloop()
	except:
		print("An error has occured")
		

if __name__ == "__main__":
	main()
	
		
		
		
		
		
		
		
		
		
		
		
		
		
