# CageClock
Cage Badge Reader log in/out

<p>Welcome to the CageClock!</p>
<p>This program keeps track of who is out on the Data Hall floor by utilizing the provided RFID Badge</p>

## Launching the program

<p>There are 2 methods of launching the program if using the the Raspberry Pi.<p>

### Desktop Shortcut

<p>There will be a shortcut on the desktop that can be utilized to launch.<br>
When double-clicked, a pop-up box will appear asking if you want to execute it or execute it in terminal.<br>
Use the execute option.</p>

### Command Line 

<p>If comfortable in the terminal, navigate to the /Programs directory then find the CageClock directory.<br>
When you are in the correct directory, you can execute the program by typing ./CageCard.py

## Managing the People

<p>There are three buttons on the bottom of the program that are the most important.<br>
Once there are names listed, there will be two buttons that appear next to the names, a Check In/Out button and a Delete button.<br>
The buttons next to the names can be hidden by pressing CTRL+H</p>

### Add Row

<p>This will allow you to add a singular person and their badge to the list.<br>
At the moment, this feature does not add the names to the names.txt document that will be covered later.</p>

### Import Names

<p>This allows you to import a list of names into the program.<br>
The document used is names.txt and it is located in the same directory as the program itself.<br>
If you want to add someone's name to the list so that any time the Import Names button is used, then you have to make sure that the name and badge number is in this format:</p>

```Last, First_Initial Badge_Number```

<p>Opening the names.txt file will show you all the names and badge IDs so just copy that format.<br>
Don't forget to save the document!!!<br>
The Import Names button should only be used whenever the program is first opened.</p>

### View Logs

</p>The View Logs button will allow you to see who has badged in/out and the timestamp of when they badged.<br>
The logs will auto rotate once they hit 25 MB. And after 7 days, the oldest file gets removed.</p>

### Check IN/OUT

<p>This allows a user to manually click the button to toggle the red/green status bar.</p>

### Delete

<p>This removes that particular name from the list.<br>
NOTE: This does not remove the name from the names.txt yet</p>


