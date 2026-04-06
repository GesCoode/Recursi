# Imperative Programming: Opdracht 2: Reversi
# By: Jeroen Versteegh

"""

IMPORT STATEMENTS
v
"""

import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext
import math
import copy
import random
import re



"""

GLOBAL VARIABLES
v
"""

# Game start variables
GridSize = 6  # Size of the board at start
P1Color = "Black"  # Base color for player 1
P2Color = "White"  # Base color for player 2
SquareColor = (145, 245, 145)  # Base color for the board a start
SquareAnimationSpeedVal = 1  # Start speed for the backboard
OffsetInfluenceVal = 1  # Random offset base
RotateIndex = 0  # Starting rotation of the board
SelectedTurn = 1  # First turn index
HistorySelectedIndex = -1  # This value so that the game starts without a move in the history highlighted
MousePosition = (0, 0)  # Mouse position on the canvas
AllowMousePressOnCanvas = False  # Disable clicking on anything but the menu in the beginning

# Player parameters
Player1Name, Player2Name = "", ""
ScorePlayer1, ScorePlayer2 = 0, 0

# Queue animations. These will decide what animation/menu to show
StartMenuStatus = True  # Start status at game launch
FlipStatus, CoinFlipStatus, BoardSetUpStatus, GameStatus, GameOverStatus = False, False, False, False, False
FullScreenStatus, SkipTurnStatus, SettingsStatus, TestGameOverStatus = False, False, False, False

# UI lay-out base settings
ExtendMovesBarEnabled, MarkersEnabled, GuidesEnabled, NumbersEnabled = True, True, True, True #Starting values
RotateEnabled, GameOverExtendEnabled = False, False

# Settings variables - Start values
P1ColorVal, P2ColorVal, ScrollBot1Val, ScrollBot2Val = 0, 0, 0, 0
BoardColorVal = 1
BackBoardSpeedVal = 2
ChipOffsetVal = 3

# Settings libraries
BoardColorLibrary = {
    "Standard": (220, 220, 220),
    "Green": (145, 245, 145),
    "Red": (255, 100, 100),
    "Blue": (100, 100, 255),
    "Yellow": (255, 255, 100),
    "Pink": (255, 100, 255)
}
SpeedLibrary = {
    "20%": 0.25,
    "50%": 0.5,
    "100%": 1,
    "150%": 1.5,
    "200%": 2,
    "500%": 5
}
ChipOffsetLibrary = {
    "None": 0,
    "40%": 0.4,
    "75%": 0.75,
    "100%": 1,
    "150%": 1.5,
    "200%": 2,
    "500%": 5
}
P1ColorOptions = ["Black", "Maroon", "Sienna", "Olive", "Navy", "Orange", "Purple"]
P2ColorOptions = ["White", "Salmon", "Peru", "Green", "Skyblue", "Yellow", "Plum"]

# Game functionality arrays
DirectionVectors = [[0, 1], [1, 1], [1, 0], [1, -1], [0, -1], [-1, -1], [-1, 0], [-1, 1]]  # Vectors for figuring out possible moves
Board, PotentialStones, MegaArray, HistoricGameData, MarkerBoard, BotBoard, CircleOffsets, FlipStone = [], [], [], [], [], [], [], []
MarkerBoardBase, MarkerBoard90, MarkerBoard180, MarkerBoard270 = [], [], [], []  # Static look-up board for 0, 90, 180 and 270 degrees rotations

# Timers for animations. Will be 0 again at a override or after completing an animation
GameFolderTimer, DrawSquareTimer, FlipTimer, SettingsTimer, GameOverTimer, GameFoldersCurrentYTimer, TestGameOverTimer, MovesFolderTimer, SkipTurnTimer = 0, 0, 0, 0, 0, 0, 0, 0, 0

# Animation position globals
QueueCoinAnimDeltaX, QueueCoinAnimDeltaY, SettingsAppearY, SettingsExtendY, GameFoldersPlayerY, GameFoldersTopBarY, HistoryFolderCappedY = 0, 0, 0, 0, 0, 0, 0
GameFoldersGuidesY, GameFoldersRotateY, GameFoldersCoordsY, HistoryNumbersX, HistoryMoveY, HistoryStartY, HistoryFolderDelta = 0, 0, 0, 0, 0, 0, 0
GameFoldersCurrentY, MovesFieldY, MovesExtendX, GameFoldersNewGameY, GameFoldersUndoY = 0, 0, 0, 0, 0



"""

DEBUG FUNCTIONS
v
"""

# Function for visualizing the board in the log
def debug(Board):  # Visualize any board in the log
    for row in Board:
        print(row)
    print('++++++++++++++++++++++++++')


# Enter functions or variables to execute at any time
def DebugKey():
    print('Enter debug functions')



"""

OVERALL GAME LOGIC
v
"""

# Main animation function - Called every 60 frames
def GameLoop():
    global CoinFlipStatus, GameStatus, FlipStatus, TestGameOverStatus, GameOverStatus, SkipTurnStatus, SettingsStatus

    # Empty non-static visuals
    canvas.delete("all")
    LowerBar.delete("all")
    UpperBar.delete("all")
    MovesBar.delete("all")

    DrawSquare() #Draw background
    SettingsFolder() #Draw settings tab

    if CoinFlipStatus:
        QueueCoinAnimation()

    if GameStatus:
        GameFolders()
        MovesFolder()
        if MarkersEnabled:
            DrawMarkers()
        if GuidesEnabled:
            DrawPossibleMoves()
        if not FlipStatus and not SkipTurnStatus and not GameOverStatus:
            QueueBotOperation()
        DrawStaticStones()

    if FlipStatus:
        QueueFlipAnimation()

    if TestGameOverStatus:
        TestGameOver()

    if GameOverStatus:
        GameOverMenu()

    if SkipTurnStatus:
        SkipTurn()

    # Queue a new frame after 1/60th of a second
    canvas.after(16, GameLoop)


# Main game logic
def GameLogic(x, y):
    global ScorePlayer1, ScorePlayer2, CurrentPlayer, Board, PotentialStones, DisplayBoard, MegaArray, SelectedTurn, HistorySelectedIndex
    global FlipStatus, FlipTimer, FlipStone, AllowMousePressOnCanvas, SpawnStone, TestGameOverStatus, TestGameOverTimer, HistoricGameData

    FlipStone.clear()

    if any(value != 0 for pos in PotentialStones for value in pos) and PotentialStones[x][
        y] > 0 and GameOverStatus == False:  #Only execute valid inputs

        #Update data
        HistoricGameData = copy.deepcopy(HistoricGameData[:SelectedTurn])
        MegaArray = copy.deepcopy(MegaArray[:SelectedTurn])

        SelectedTurn += 1

        AllowMousePressOnCanvas = False
        SpawnStone = (x, y)

        NewStones = CheckIfSpotIsAvailable(x, y, CurrentPlayer)  # Returns index array of stone that turn
        for stone in NewStones:  # Updates the stones to correct player
            Board[stone[0]][stone[1]] = CurrentPlayer
            FlipStone.append(stone)

        DisplayBoard = copy.deepcopy(Board)
        Board[x][y] = CurrentPlayer

        MegaArray.append(copy.deepcopy(Board))

        ScorePlayer1 = sum(row.count(1) for row in Board)
        ScorePlayer2 = sum(row.count(2) for row in Board)

        ChangeCurrentPlayer()

        # Queue animations
        FlipStatus = True
        FlipTimer = 0
        TestGameOverStatus = True
        TestGameOverTimer = 0

        PotentialStones = copy.deepcopy(BaseBoard)

        UpdateHistoricGameData(x, y)

        HistorySelectedIndex = len(HistoricGameData)

        # Update the PotentialStones array
        for Y in range(GridSize):
            for X in range(GridSize):
                CheckIfSpotIsAvailable(X, Y, CurrentPlayer)

    # Temporarily erase stones that need to be flipped
    for i in range(len(FlipStone)):
        startx = FlipStone[i][1]
        starty = FlipStone[i][0]
        DisplayBoard[starty][startx] = 0



"""

GAME DATA
v
"""

# Initialize information upon start new game
def ParseGameInformation():  # Initialize variables for game state
    global CoinFlipStatus, CoinFlipAnimationTimer, Angle, TossColor, TossVelocity, TestGameOverTimer, GameOverTimer
    global GridSize, DropDownBoardVar, Player1NameEntry, Player2NameEntry, DropDownStartingPlayerVar, Player1Name, Player2Name, BaseBoard
    global ShadowFrame, OutlineFrame, Frame, CurrentPlayer, StoneSize, Board, PotentialStones, StartMenuStatus, MarkerBoard
    global MarkerBoardBase, MarkerBoard90, MarkerBoard180, MarkerBoard270, MegaArray, DisplayBoard, StartPlayer, BotBoard
    global GameOverStatus, GameOverTimer, GameOverExtendEnabled, Options, Bounceable, QueueCoinAnimDeltaX, QueueCoinAnimDeltaY, Bounces, FlipTimer
    global ScorePlayer1, ScorePlayer2, GameStatus, AllowMousePressOnCanvas, SettingsStatus

    # Set status
    GameOverExtendEnabled = True
    AllowMousePressOnCanvas = True
    CoinFlipStatus = True
    StartMenuStatus = False
    GameStatus = False
    GameOverStatus = False
    SettingsStatus = False

    # Cointoss calculations
    Bounces = 1
    Bounceable = True
    QueueCoinAnimDeltaX = 0
    QueueCoinAnimDeltaY = 0
    StoneSize = (500 / GridSize) / 1.25
    Angle = math.radians(random.randint(150, 210))
    TossVelocity = random.randint(6, 14)

    # Empty arrays
    BaseBoard = []
    Board = []
    PotentialStones = []
    MarkerBoard = []
    MarkerBoardBase = []
    MarkerBoard90 = []
    MarkerBoard180 = []
    MarkerBoard270 = []

    # Parse the GridSize input. Lower limit is 4 and have it be an even number
    try:
        match = re.match(r"(\d+)", DropDownBoardVar.get())
        if match:
            GridSizePotential = int(match.group(1))
            if GridSizePotential < 4:
                GridSize = 4
            elif GridSizePotential % 2:
                GridSize = GridSizePotential + 1
            else:
                GridSize = GridSizePotential
    except:
        GridSize = 6

    # Limit GridSize to 26x26
    if GridSize > 26:
        GridSize = 26

    # Decide on the players names and limit length to 7 characters
    if Player1NameEntry.get() != "Enter name (max 8)" and Player1NameEntry.get() != "":
        Player1Name = Player1NameEntry.get()
        if len(Player1Name) > 8:
            Player1Name = Player1Name[0:8]
    else:
        Player1Name = P1Color

    if Player2NameEntry.get() != "Enter name (max 8)" and Player2NameEntry.get() != "":
        Player2Name = Player2NameEntry.get()
        if len(Player2Name) > 8:
            Player2Name = Player2Name[0:8]
    else:
        Player2Name = P2Color

    #Reset timers
    GameOverTimer = 0
    TestGameOverTimer = 20
    GameOverTimer = 0
    CoinFlipAnimationTimer = 0
    FlipTimer = 0

    # Set starting player
    if DropDownStartingPlayerVar.get() == Options[0]:
        StartPlayer = 2
    elif DropDownStartingPlayerVar.get() == Options[1]:
        StartPlayer = 1
    else:
        StartPlayer = random.randint(1, 2)

    CurrentPlayer = StartPlayer

    # Generate arrays
    Alphabet = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U",
                "V", "W", "X", "Y", "Z"]

    for i in range(GridSize):  # Create BaseBoard and MarkerBoard
        temp1 = []
        temp2 = []
        temp3 = []
        temp4 = []
        BaseBoard.append([0] * GridSize)
        for j in range(GridSize):
            temp1.append(Alphabet[j] + str(GridSize - i))
            temp2.append(Alphabet[i] + str(j + 1))
            temp3.append(Alphabet[GridSize - j - 1] + str(i + 1))
            temp4.append(Alphabet[GridSize - i - 1] + str(GridSize - j))

        MarkerBoard.append(temp1)
        MarkerBoardBase.append(temp1)
        MarkerBoard90.append(temp2)
        MarkerBoard180.append(temp3)
        MarkerBoard270.append(temp4)

    InitializeRandomOffsets()
    Board = copy.deepcopy(BaseBoard)
    PotentialStones = copy.deepcopy(BaseBoard)
    MegaArray.append(Board)
    UpdateHistoricGameData(GridSize // 2 - 1, GridSize // 2 - 1)
    SetStartingPieces(Board, CurrentPlayer)
    DisplayBoard = copy.deepcopy(Board)
    BotBoard = copy.deepcopy(BaseBoard)

    # Generate BotBoard values
    for o in range(GridSize):
        for p in range(GridSize):
            Jump = 500 / (GridSize - 1)
            OVal = 40 * -math.sin((o * Jump * math.pi) / 500) + 40
            PVal = 40 * -math.sin((p * Jump * math.pi) / 500) + 40
            BotBoard[o][p] = int(OVal + PVal) + random.randint(0, 20)

    # Generate PotentialStones array
    for x in range(GridSize):
        for y in range(GridSize):
            CheckIfSpotIsAvailable(x, y, CurrentPlayer)

    # Set starting score for both players to two
    HistoricGameData[0][1] = 2
    HistoricGameData[0][2] = 2

    ScorePlayer1 = HistoricGameData[0][1]
    ScorePlayer2 = HistoricGameData[0][2]

    # Destroy StartMenu frames
    ShadowFrame.destroy()
    OutlineFrame.destroy()
    Frame.destroy()

    # Set winner of the CoinToss
    if CurrentPlayer == 2:
        TossColor = P2Color
    else:
        TossColor = P1Color


# Fill RandomOffset array with random offsets
def InitializeRandomOffsets():
    global CircleOffsets, GridSize
    OffsetVariable = 36 / GridSize
    CircleOffsets = []
    for i in range(GridSize):
        TempRow = []
        for j in range(GridSize):
            XOffset = random.uniform(-OffsetVariable, OffsetVariable)
            YOffset = random.uniform(-OffsetVariable, OffsetVariable)
            TempRow.append((XOffset, YOffset))
        CircleOffsets.append(TempRow)


# Decide if a bot or a player operation is to be performed
def QueueBotOperation():
    global BotP1Val, BotP2Val

    if CurrentPlayer == 2 and BotP1Val.get():
        BestCoor = DecideBotBoard()
        GameLogic(BestCoor[0], BestCoor[1])

    elif CurrentPlayer == 1 and BotP2Val.get():
        BestCoor = DecideBotBoard()
        GameLogic(BestCoor[0], BestCoor[1])


# Calculate and fill BotBoard with heuristic data - AI algorithm
def DecideBotBoard():
    global BotBoard, PotentialStones
    Largest = 0
    Coor = [None, None]
    if CurrentPlayer == 2:
        Difficulty = random.randint(0, BotP1Difficulty ** 3)
    else:
        Difficulty = random.randint(0, BotP2Difficulty ** 3)

    for x in range(GridSize):
        for y in range(GridSize):
            AddVal1 = BotBoard[x][y]
            if PotentialStones[x][y] == 0:
                Divider = 1
            else:
                Divider = PotentialStones[x][y]
            AddVal2 = (PotentialStones[x][y] // Divider) * 100 + PotentialStones[x][y] * 10
            if AddVal1 + AddVal2 + Difficulty > Largest:
                Largest = AddVal1 + AddVal2 + Difficulty
                Coor = [x, y]
    return Coor


# Ask if the game is still valid
def TestGameOver():
    global CurrentPlayer, TestGameOverTimer, TestGameOverStatus, GameOverStatus, SkipTurnStatus, SkipTurnTimer, SelectedTurn, GameOverExtendEnabled

    TestGameOverTimer += 1

    if TestGameOverTimer >= 20: #Wait 20 frames before deciding if it's game over
        TestGameOverTimer = 20
        if not any(value != 0 for pos in PotentialStones for value in pos):
            SkipTurnTimer = 0
            ChangeCurrentPlayer()

            for Y in range(GridSize):
                for X in range(GridSize):
                    CheckIfSpotIsAvailable(X, Y, CurrentPlayer)

            if not any(value != 0 for pos in PotentialStones for value in pos):
                ChangeCurrentPlayer()
                GameOverExtendEnabled = True
                GameOverStatus = True
                TestGameOverTimer = 1
                SelectedTurn -= 1
            else:
                SkipTurnStatus = True

        TestGameOverStatus = False


# Sets the starting pieces of the board after the CoinToss
def SetStartingPieces(Board, StartingPlayer):
    mid = GridSize // 2
    Board[mid - 1][mid - 1] = StartingPlayer % 2 + 1
    Board[mid - 1][mid] = (StartingPlayer + 1) % 2 + 1
    Board[mid][mid - 1] = (StartingPlayer + 1) % 2 + 1
    Board[mid][mid] = StartingPlayer % 2 + 1


# Will change the current player to the other
def ChangeCurrentPlayer():
    global CurrentPlayer
    if CurrentPlayer == 1:  # Gives turn to other player
        CurrentPlayer = 2
    else:
        CurrentPlayer = 1


# Give a coordinate and check if it's valid and also updates the PotentialStones array
def CheckIfSpotIsAvailable(X, Y, CurrentPlayer):
    global PotentialStones
    if Board[X][Y] == 0: #Is place empty
        ConvertStones = []
        for direction in DirectionVectors: #Look in each direction
            TempStones = []
            RelativeX, RelativeY = 0, 0
            while True:
                RelativeX += direction[0]
                RelativeY += direction[1]
                if not (0 <= X + RelativeX < GridSize and 0 <= Y + RelativeY < GridSize):
                    break
                num = Board[X + RelativeX][Y + RelativeY]
                if num == 0:
                    break
                elif num == CurrentPlayer:
                    if TempStones:
                        ConvertStones.extend(TempStones) #Append the stones that will be flipped
                        PotentialStones[X][Y] += len(TempStones) #If possible, then add the stones to PotentialStonesArray
                    break
                else:
                    TempStones.append([X + RelativeX, Y + RelativeY])

        return ConvertStones #Always return the array with the coordinates of the stones that can be flipped


# Append new moves to the HistoricGameData array
def UpdateHistoricGameData(X, Y):  # Turn, Score player 1, Score player 2, by player, new stone, flipstone
    global SelectedTurn, ScorePlayer1, ScorePlayer2, CurrentPlayer, FlipStone, HistoricGameData, StartPlayer

    TempList = []
    TempList.append(SelectedTurn)
    TempList.append(ScorePlayer1)
    TempList.append(ScorePlayer2)
    if SelectedTurn == 1:
        TurnBy = StartPlayer % 2 + 1
        NewStone = None
    elif CurrentPlayer == 2:
        TurnBy = 1
        NewStone = [X, Y]
    else:
        TurnBy = 2
        NewStone = [X, Y]

    TempList.append(TurnBy)
    TempList.append(NewStone)
    TempFlip = copy.deepcopy(FlipStone)
    TempList.append(TempFlip)
    TempList.append((RotateIndex // 3) % 4)

    HistoricGameData.append(TempList)


# Rotates the board 270 degrees
def RotateBoard():  # Rotate the board -90 degrees
    global Board, DisplayBoard, PotentialStones, MarkerBoard, RotateIndex

    #Copy old data into temporary arrays
    BoardMatrix = copy.deepcopy(BaseBoard)
    PotentialStonesMatrix = copy.deepcopy(BaseBoard)
    MarkerMatrix = copy.deepcopy(BaseBoard)

    #Update rotation index of HistoryArray
    RotateIndex += 1

    #Use Matrix transformation to rotate the arrays 270 degrees
    rows = len(Board)
    for r in range(rows):
        for c in range(rows):
            BoardMatrix[c][rows - 1 - r] = Board[r][c]
            PotentialStonesMatrix[c][rows - 1 - r] = PotentialStones[r][c]
            MarkerMatrix[c][rows - 1 - r] = MarkerBoard[r][c]

    #Put the temporary arrays back into the global arrays
    Board = copy.deepcopy(BoardMatrix)
    DisplayBoard = copy.deepcopy(BoardMatrix)
    PotentialStones = copy.deepcopy(PotentialStonesMatrix)
    MarkerBoard = copy.deepcopy(MarkerMatrix)



"""

UTILITIES
v
"""

# Launches prompt and exports history to a textfile
def Export():
    global HistoricGameData, Player1Name, Player2Name, MegaArray
    Text = ''
    # For each item in MegaArray, create a data point
    for i in range(len(MegaArray)):
        # Retrieve information and parse it into the Text variable
        Turn = HistoricGameData[i][0]
        if HistoricGameData[i][3] == 1:
            Player = Player1Name
        else:
            Player = Player2Name

        FlippedText = ''

        if HistoricGameData[i][6] == 0:
            Marker = MarkerBoardBase
        elif HistoricGameData[i][6] == 1:
            Marker = MarkerBoard270
        elif HistoricGameData[i][6] == 2:
            Marker = MarkerBoard180
        else:
            Marker = MarkerBoard90
        for j in range(len(HistoricGameData[i][5])):
            FlippedText += CoordinateToMarker(HistoricGameData[i][5][j], Marker) + ", "

        Move = CoordinateToMarker(HistoricGameData[i][4], Marker)
        if Turn == 1:
            Move = "Starting pieces"

        Ind = len(FlippedText)

        if Ind > 0:
            FlippedText = FlippedText[:(Ind - 2)]
        else:
            FlippedText = 'None'

        Scp1 = HistoricGameData[i][1]
        Scp2 = HistoricGameData[i][2]
        P1 = Player1Name
        P2 = Player2Name
        ExportBoard = copy.deepcopy(BaseBoard)
        for x in range(GridSize):
            for y in range(GridSize):
                TempVal = MegaArray[i][x][y]
                ExportBoard[y][x] = TempVal

        for _ in range(HistoricGameData[i][6]):
            ExportBoardTemp = copy.deepcopy(BaseBoard)
            for r in range(GridSize):
                for c in range(GridSize):
                    ExportBoardTemp[c][GridSize - 1 - r] = ExportBoard[r][c]
            ExportBoard = copy.deepcopy(ExportBoardTemp)

        Alphabet = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T",
                    "U",
                    "V", "W", "X", "Y", "Z"]

        Text += f'Turn: {Turn}\n' \
                f'Played by: {Player}\n' \
                f'Move: {Move}\n' \
                f'Flipped pieces by {Player}: {FlippedText}\n' \
                f'Score for {P1} after this move: {Scp1}\n' \
                f'Score for {P2} after this move: {Scp2}\n'
        TempNum = 0
        Lines = ""

        Text += "\n"

        for row in ExportBoard:
            TempNum += 1
            Text += (str(TempNum) + "     " + " | ".join(map(str, row))) + "\n"

        for Index in range(GridSize):
            Lines += Alphabet[Index] + "   "

        Text += f'\n      {Lines}'
        Text += '\n----------------------------------'
        Text += '\n\n\n '

    # Specify and save to a file path
    FilePath = filedialog.asksaveasfilename(defaultextension=".txt",
                                            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])

    if FilePath:
        with open(FilePath, 'w') as File:
            File.write(Text)


# Converts tuples to the letter + number notation
def CoordinateToMarker(Coor, ImplementedMarkerBoard):
    if Coor != None:
        x, y = Coor
    else:
        return ""
    return ImplementedMarkerBoard[x][y]


# Draw a circle with predetermined (x,y), radius, color and offset(GridX, GridY)
def DrawCircle(x, y, radiusx, radiusy, FillColor, GridX, GridY):
    global OffsetInfluenceVal
    if FillColor == 1:
        FillColor = "White"
    elif FillColor == 2:
        FillColor = "Black"
    else:
        pass
    XOffset, YOffset = CircleOffsets[GridX][GridY]
    ShadowOffset = 500 / GridSize / 16
    canvas.create_oval(x - radiusx + XOffset * OffsetInfluenceVal + ShadowOffset,
                       y - radiusy + YOffset * OffsetInfluenceVal + ShadowOffset,
                       x + radiusx + XOffset * OffsetInfluenceVal + ShadowOffset,
                       y + radiusy + YOffset * OffsetInfluenceVal + ShadowOffset,
                       fill="DarkSlateGray")
    canvas.create_oval(x - radiusx + XOffset * OffsetInfluenceVal, y - radiusy + YOffset * OffsetInfluenceVal,
                       x + radiusx + XOffset * OffsetInfluenceVal, y + radiusy + YOffset * OffsetInfluenceVal,
                       fill=FillColor)


# Draw a rounded rectangle
def DrawRoundRectangle(screen, x1, y1, x2, y2, radius=25, **kwargs):
    # Write out a tons of points
    points = [x1 + radius, y1, x1 + radius, y1, x2 - radius, y1, x2 - radius, y1, x2, y1,
              x2, y1 + radius, x2, y1 + radius, x2, y2 - radius, x2, y2 - radius, x2, y2,
              x2 - radius, y2, x2 - radius, y2, x1 + radius, y2, x1 + radius, y2, x1, y2,
              x1, y2 - radius, x1, y2 - radius, x1, y1 + radius, x1, y1 + radius, x1, y1]

    # Make a polygon inside these points
    screen.create_polygon(points, **kwargs, smooth=True)


# Input rgb values and get a hexcode in return
def RGBToHex(r, g, b):
    return '#{:02x}{:02x}{:02x}'.format(r, g, b)


# Introduces easing into a value 0 to 1 - Time is the counter and duration is how many frames it takes for 0 to got to 1
def EaseZeroOne(Time, duration):
    # Get the steps that each frame will take
    Time /= duration / 2

    # Easing function using ^2
    if Time < 1:
        return 0.5 * (Time ** 2)
    Time -= 1
    return -0.5 * (Time * (Time - 2)) + 0.5


# Eases the value 0 to 1 and back to 0
def EaseZeroOneZero(Time, duration):
    # Divide by time to get step length
    Time /= duration / 2

    # Ease in the function
    if Time < 1:
        return 0.5 * (Time * Time)

    # Reverse the function with easing
    Time = 1 - Time % 1
    return -0.5 * (Time * (Time - 2))


# Will exit full screen or exit the program
def ExitFullSreen(event):
    global FullScreenStatus

    # If already in full screen, then just minimize
    if FullScreenStatus:
        FullScreenStatus = False
        root.attributes('-fullscreen', False)
    else:
        root.quit()



"""

UX
v
"""

# Called upon when opening the program. Initializes the root and screen sections
def InitStartFrame():
    global canvas, root, LowerBar, UpperBar, MovesBar

    # Create root
    root = tk.Tk()
    root.title("Recursi - Jeroen Versteegh")
    root.geometry("1200x1080")
    root.configure(bg='darkgreen')
    root.bind("<Escape>", ExitFullSreen)

    # Make full screen
    SettingsFullScreenButtonPress()

    # Canvas
    canvas = tk.Canvas(root, width=500, height=500)
    canvas.pack()
    canvas.place(relx=0.5, rely=0.5, anchor='center')
    canvas.bind("<Button-1>", CanvasClick)
    canvas.bind("<Motion>", CanvasHover)

    # Lower bar
    LowerBar = tk.Canvas(root, width=500, height=75, background="DarkGreen", highlightthickness=0)
    LowerBar.pack()
    LowerBar.place(relx=0.5, rely=0.5, y=289, anchor='center')
    LowerBar.bind("<Button-1>", LowerBarClick)

    # Upper bar
    UpperBar = tk.Canvas(root, width=500, height=75, background="DarkGreen", highlightthickness=0)
    UpperBar.pack()
    UpperBar.place(relx=0.5, rely=0.5, y=-290, anchor='center')
    UpperBar.bind("<Button-1>", UpperBarClick)

    # Moves bar
    MovesBar = tk.Canvas(root, width=300, height=500, background="DarkGreen", highlightthickness=0)
    MovesBar.pack()
    MovesBar.place(relx=0.5, rely=0.5, x=402, anchor='center')
    MovesBar.bind("<ButtonPress-1>", HistoryClick)
    MovesBar.bind("<B1-Motion>", HistoryDrag)
    MovesBar.bind("<ButtonRelease-1>", HistoryRelease)
    MovesBar.bind("<MouseWheel>", HistoryScroll)

    # Logo
    Logo = tk.Canvas(root, width=500, height=94, background="DarkGreen", highlightthickness=0)
    Logo.place(relx=0.5, rely=0.5, y=-394, anchor='n')

    Logo.create_text(255, 52, text="RECURSI", fill="BLUE", font=('Helvetica 85 bold'))
    Logo.create_text(255, 47, text="RECURSI", fill="RED", font=('Helvetica 85 bold'))
    Logo.create_text(250, 52, text="RECURSI", fill="GREEN", font=('Helvetica 85 bold'))
    Logo.create_text(250, 47, text="RECURSI", fill="WHITE", font=('Helvetica 85 bold'))

    # Start game
    GameLoop()  # Start counters and animations
    StartMenu()  # Launch the menu screen

    Settings()
    SettingsAcceptButtonPress()

    # Bind debug key '/'
    root.bind("/", DebugKey)

    # Here goes the mainloop
    root.mainloop()


# Start menu screen
def StartMenu():
    global ShadowFrame, OutlineFrame, Frame, DropDownBoardVar, Player1NameEntry, Player2NameEntry
    global DropDownStartingPlayerVar, StartMenuStatus, BotP1Val, BotP2Val

    # Update status
    StartMenuStatus = True

    # Create frames and effects that look nice
    ShadowFrame = tk.Frame(root, bg='darkgreen', width=241, height=430)
    ShadowFrame.place(relx=0.5, rely=0.5, anchor="center", x=20, y=20)  # Offset position for shadow effect

    OutlineFrame = tk.Frame(root, bg='Black', width=247, height=430)
    OutlineFrame.place(relx=0.5, rely=0.5, anchor="center")

    Frame = tk.Frame(root, bg='green', width=200, height=800)
    Frame.place(relx=0.5, rely=0.5, anchor="center")

    Shadow1 = tk.Frame(Frame, bg='#004000', width=200, height=800)
    Shadow1.pack(pady=(10, 3), padx=10)

    Shadow2 = tk.Frame(Frame, bg='#004000', width=200, height=800)
    Shadow2.pack(pady=3)

    Shadow3 = tk.Frame(Frame, bg='#004000', width=200, height=800)
    Shadow3.pack(pady=3)

    Shadow4 = tk.Frame(Frame, bg='#004000', width=200, height=800)
    Shadow4.pack(pady=3)

    # Subframes are for the widgets in the menu
    SubFrame1 = tk.Frame(Shadow1, bg='darkgreen', width=200, height=800)
    SubFrame1.pack(pady=(0, 7))

    SubFrame2 = tk.Frame(Shadow2, bg='darkgreen', width=200, height=800)
    SubFrame2.pack(pady=(0, 7))

    SubFrame3 = tk.Frame(Shadow3, bg='darkgreen', width=200, height=800)
    SubFrame3.pack(pady=(0, 7))

    SubFrame4 = tk.Frame(Shadow4, bg='darkgreen', width=200, height=800)
    SubFrame4.pack(pady=(0, 7))

    SubFrame5 = tk.Frame(Frame, bg='#004000', width=200, height=800)
    SubFrame5.pack(pady=5)

    SubFrame6 = tk.Frame(Frame, bg='green', width=200, height=800)
    SubFrame6.place(x=170, y=370)

    # Player 1 widget
    Player1Container = tk.Frame(SubFrame1, bg='darkgreen')
    Player1Container.pack(side=tk.TOP, pady=10)

    Player1Label = tk.Label(Player1Container, font=("Arial", 14, "bold"), text="PLAYER 1", bg='darkgreen', fg="white")
    Player1Label.pack(side=tk.LEFT)

    CanvasPlayer1 = tk.Canvas(Player1Container, width=16, height=16, bg=P1Color)
    CanvasPlayer1.pack(side=tk.LEFT, padx=5)

    Player1NameEntry = tk.Entry(SubFrame1)
    Player1NameEntry.insert(0, "Enter name (max 8)")
    Player1NameEntry.pack(side=tk.LEFT, pady=5, padx=5)

    LabelBotP1 = tk.Label(SubFrame1, text="Bot: ", font=("Arial", 11), bg='darkgreen', fg="white")
    LabelBotP1.pack(side=tk.LEFT, padx=(25, 0))

    BotP1Val = tk.BooleanVar()
    BotP1ValVis = tk.Checkbutton(SubFrame1, variable=BotP1Val, bg='darkgreen')
    BotP1ValVis.pack(side=tk.LEFT)

    # Player 2 widget
    Player2Container = tk.Frame(SubFrame2, bg='darkgreen')
    Player2Container.pack(side=tk.TOP, pady=10)

    Player2Label = tk.Label(Player2Container, font=("Arial", 14, "bold"), text="PLAYER 2", bg='darkgreen', fg="white")
    Player2Label.pack(side=tk.LEFT)

    CanvasPlayer2 = tk.Canvas(Player2Container, width=16, height=16, bg=P2Color)
    CanvasPlayer2.pack(side=tk.LEFT, padx=5)

    Player2NameEntry = tk.Entry(SubFrame2)
    Player2NameEntry.insert(0, "Enter name (max 8)")
    Player2NameEntry.pack(side=tk.LEFT, pady=5, padx=5)

    LabelBotP2 = tk.Label(SubFrame2, text="Bot: ", font=("Arial", 11), bg='darkgreen', fg="white")
    LabelBotP2.pack(side=tk.LEFT, padx=(25, 0))

    BotP2Val = tk.BooleanVar()
    BotP2ValVis = tk.Checkbutton(SubFrame2, variable=BotP2Val, bg='darkgreen')
    BotP2ValVis.pack(side=tk.LEFT)

    # Board size widget
    BoardSizeContainer = tk.Frame(SubFrame3, bg='darkgreen')
    BoardSizeContainer.pack(side=tk.TOP, pady=10)

    BoardSizeLabel = tk.Label(BoardSizeContainer, font=("Arial", 14, "bold"), text="BOARD", bg='darkgreen', fg="white")
    BoardSizeLabel.pack(side=tk.LEFT)

    CanvasBoardSize = tk.Canvas(BoardSizeContainer, width=16, height=16, bg='white')
    CanvasBoardSize.pack(side=tk.LEFT, padx=5)

    DropDownBoardVar = tk.StringVar()
    GridSizeDropDown = ttk.Combobox(SubFrame3, textvariable=DropDownBoardVar)
    GridSizeDropDown['values'] = ['4x4', '6x6', '8x8', '10x10', '12x12', '14x14', '16x16', '18x18', '20x20', '22x22',
                                  '24x24', '26x26']
    GridSizeDropDown.current(1)
    GridSizeDropDown.pack(side=tk.LEFT, pady=5, padx=(5, 75))

    # Update the square color preview next to the board size widget
    r, g, b = SquareColor
    BoardColorPreviewFull = RGBToHex(r, g, b)
    CanvasBoardSize.create_rectangle(0, 0, 10, 10, fill=BoardColorPreviewFull, width=0)
    CanvasBoardSize.create_rectangle(10, 10, 22, 22, fill=BoardColorPreviewFull, width=0)
    r -= 100
    g -= 100
    b -= 100
    BoardColorPreviewHalf = RGBToHex(r, g, b)

    CanvasBoardSize.create_rectangle(10, 0, 22, 10, fill=BoardColorPreviewHalf, width=0)
    CanvasBoardSize.create_rectangle(0, 10, 10, 22, fill=BoardColorPreviewHalf, width=0)

    # Starting Player
    StartingPlayerLabel = tk.Label(SubFrame4, width=18, font=("Arial", 14, "bold"), text="STARTING PLAYER",
                                   bg='darkgreen', fg="white")
    StartingPlayerLabel.pack(pady=10)

    Options = ["Random", f"{P1Color}", f"{P2Color}"]
    DropDownStartingPlayerVar = tk.StringVar()
    StartingPlayerDropDown = ttk.Combobox(SubFrame4, textvariable=DropDownStartingPlayerVar)
    StartingPlayerDropDown['values'] = Options
    StartingPlayerDropDown.current(0)
    StartingPlayerDropDown.pack(side=tk.LEFT, pady=5, padx=5)

    # Start button
    StartButton = tk.Button(SubFrame5, font=("Arial", 14, "bold"), text="START", command=ParseGameInformation,
                            bg='gold', fg='black')
    StartButton.pack(pady=(0, 5), side=tk.LEFT)

    # Info button
    InfoButton = tk.Button(SubFrame6, font=("Arial", 14, "italic"), text="i", command=LaunchInfo,
                           bg='white', fg='black', width=2, height=1)
    InfoButton.pack(pady=(6, 0), padx=(30, 0))


# Game over screen
def GameOverMenu():
    global GameOverTimer, GameOverExtendEnabled, GameOverStatus

    # Ease in the menu
    if GameOverExtendEnabled:
        GameOverTimer += 1
        GameOverExtendEnabled = True
    else:
        GameOverTimer -= 1

    if GameOverTimer >= 40:
        GameOverTimer = 40
        YMove = 400

    elif GameOverTimer <= 0 and GameOverExtendEnabled == False:
        GameOverTimer = 0
        YMove = 0
        GameOverStatus = False

    else:
        YMove = EaseZeroOne(GameOverTimer, 40) * 400

    # Set the winner
    if ScorePlayer1 > ScorePlayer2:
        SP1Win = "WINNER"
        SP2Win = ""
    elif ScorePlayer2 > ScorePlayer1:
        SP1Win = ""
        SP2Win = "WINNER"
    else:
        SP1Win = "TIE"
        SP2Win = "TIE"

    # Find location of the mouse on the canvas
    x = canvas.winfo_pointerx() - canvas.winfo_rootx()
    y = canvas.winfo_pointery() - canvas.winfo_rooty()

    # Change colors upon hovering over the buttons
    ExportOutline = "firebrick"
    ExportFrame = "red"
    ExportText = "Goldenrod"
    if 305 < x < 450 and 180 < y < 215:  # Export
        ExportOutline = "Black"
        ExportFrame = "White"
        ExportText = "Black"

    NewGameFrame = "Orange"
    NewGameText = "White"
    if 275 < x < 450 and 300 < y < 350:  # New game
        NewGameFrame = "White"
        NewGameText = "Black"

    RestartFrame = "Orange"
    RestartText = "White"
    if 50 < x < 225 and 300 < y < 350:  # Restart
        RestartFrame = "White"
        RestartText = "Black"

    # Draw the menu
    DrawRoundRectangle(canvas, 0, -50, 500, YMove, radius=40, fill="#ebc400")
    DrawRoundRectangle(canvas, 0, -50, 500, YMove - 25, radius=40, fill="Gold")
    canvas.create_text(250, YMove - 320, text="GAME OVER", fill="Goldenrod", font=('Helvetica 50 bold'))
    canvas.create_text(75, YMove - 260, fill="White", font=('Helvetica 25 bold'), justify='right',
                       text="                      \n"
                            f"{Player2Name}: {ScorePlayer1}")
    canvas.create_text(75, YMove - 220, fill="Black", font=('Helvetica 25 bold'), justify='right',
                       text="                      \n"
                            f"{Player1Name}: {ScorePlayer2}")
    canvas.create_text(250, YMove - 249, fill="Goldenrod", font=('Helvetica 15 bold'), justify='left',
                       text="                       \n"
                            f"{SP1Win}")
    canvas.create_text(250, YMove - 209, fill="Goldenrod", font=('Helvetica 15 bold'), justify='left',
                       text="                       \n"
                            f"{SP2Win}")
    canvas.create_text(355, YMove - 260, fill="Goldenrod", font=('Helvetica 25 bold'), justify='right',
                       text="                      \n"
                            f"TURNS: {SelectedTurn}")

    DrawRoundRectangle(canvas, 305, YMove - 220, 450, YMove - 185, radius=15, fill=ExportOutline)  # Export
    DrawRoundRectangle(canvas, 308, YMove - 217, 447, YMove - 188, radius=15, fill=ExportFrame)
    canvas.create_text(376, YMove - 201, fill=ExportText, font=('Helvetica 20 bold'), justify='right', text="EXPORT..")

    DrawRoundRectangle(canvas, 50, YMove - 100, 225, YMove - 50, radius=25, fill=RestartFrame)  # Restart
    canvas.create_text(137.5, YMove - 75, text="RESTART", fill=RestartText, font=('Helvetica 20 bold'))

    DrawRoundRectangle(canvas, 275, YMove - 100, 450, YMove - 50, radius=25, fill=NewGameFrame)  # Menu
    canvas.create_text(362.5, YMove - 75, text="MENU", fill=NewGameText, font=('Helvetica 20 bold'))

    TriangleCoor = [230, YMove - 4, 250, YMove - 24, 270, YMove - 4]  # Collapse
    canvas.create_polygon(TriangleCoor, outline='Goldenrod', fill='Gold', width=1)


# Skip turn screen
def SkipTurn():
    global SkipTurnTimer, SkipTurnStatus, CurrentPlayer

    # Add one to the timer
    SkipTurnTimer += 1

    # Move the menu and after that, wait for 40 frames
    if 40 <= SkipTurnTimer < 80:
        YMove = 400
    else:
        YMove = EaseZeroOne(SkipTurnTimer, 40) * 400

    # Close the menu again
    if 80 <= SkipTurnTimer < 120:
        YMove = 400 + (1 - EaseZeroOne(SkipTurnTimer - 80, 40) * 400)
    elif SkipTurnTimer >= 140:
        SkipTurnStatus = False

    # Draw whoever is skipping the turn
    if CurrentPlayer == 1:
        name = Player1Name
        ColorIn = Player2Name
        ColorOut = Player1Name
    else:
        name = Player2Name
        ColorIn = Player1Name
        ColorOut = Player2Name

    DrawRoundRectangle(canvas, 0, -50, 500, YMove, radius=40, fill="#ebc400")
    DrawRoundRectangle(canvas, 0, -50, 500, YMove - 25, radius=40, fill="Gold")
    canvas.create_text(402, YMove - 48, text=" Skips turn", fill=ColorIn, font=('Helvetica 20 bold'))
    canvas.create_text(400, YMove - 50, text=" Skips turn", fill=ColorOut, font=('Helvetica 20 bold'))
    canvas.create_text(222, YMove - 62, text=name, fill=ColorIn, font=('Helvetica 50 bold'))
    canvas.create_text(220, YMove - 64, text=name, fill=ColorOut, font=('Helvetica 50 bold'))


# Settings screen
def Settings():
    global SettingsFrame, BoardSelectedColorVar, ChipOffsetSelectedVariatonVar, BackBoardSelectedSpeedVar, P2SelectedColorVar
    global P1SelectedColorVar, P1ColorVal, P2ColorVal, BoardColorVal, ScrollBot1Val, ScrollBot2Val, BackBoardSpeedVal, ChipOffsetVal

    # Set main frame of the Settings
    SettingsFrame = tk.Canvas(root, width=298, height=428, bg='Blue', highlightthickness=2, highlightbackground="Black")
    SettingsFrame.place(relx=0.5, rely=0.5, anchor="center")

    # Bind a buttonclick modifier to it for interactivity
    SettingsFrame.bind("<Button-1>", CanvasClickSettings)

    # Draw the upper portion
    SettingsFrame.create_rectangle(0, 0, 300, 470, fill='Silver')
    DrawRoundRectangle(SettingsFrame, 247, 0, 302, 55, radius=25, fill="Black")
    DrawRoundRectangle(SettingsFrame, 250, 3, 299, 52, radius=25, fill="White")
    SettingsFrame.create_rectangle(280, 3, 299, 20, fill="white", width=0)
    SettingsFrame.create_line(258, 11, 291, 44, width=6)
    SettingsFrame.create_line(258, 44, 291, 11, width=6)
    SettingsFrame.create_text(124, 39, text="SETTINGS", fill='DarkSlateGrey', font=('Helvetica 32 bold'))
    SettingsFrame.create_line(19, 63, 284, 63, width=2, fill='DarkSlateGrey')

    # Player 1 Label
    SettingsFrame.create_text(150, 70, fill='DarkSlateGrey', font=('Helvetica 15 bold'), justify='left',
                              text='                                            \n'
                                   'PLAYER 1 COLOR: ')

    P1SelectedColorVar = tk.StringVar(root)
    P1SelectedColorVar.set(P1ColorOptions[P1ColorVal])

    P1ColorMenu = tk.OptionMenu(SettingsFrame, P1SelectedColorVar, *P1ColorOptions)
    P1ColorMenu.config(width=7, height=0, indicatoron=False, cursor='hand2', font=('Helvetica', 9),
                       highlightthickness=0)
    P1ColorMenu.place(relx=0.732, rely=0.158)

    # Player 2 Label
    SettingsFrame.create_text(150, 100, fill='DarkSlateGrey', font=('Helvetica 15 bold'), justify='left',
                              text='                                            \n'
                                   'PLAYER 2 COLOR: ')

    P2SelectedColorVar = tk.StringVar(root)
    P2SelectedColorVar.set(P2ColorOptions[P2ColorVal])

    P2ColorMenu = tk.OptionMenu(SettingsFrame, P2SelectedColorVar, *P2ColorOptions)
    P2ColorMenu.config(width=7, height=0, indicatoron=False, cursor='hand2', font=('Helvetica', 9),
                       highlightthickness=0)
    P2ColorMenu.place(relx=0.732, rely=0.228)

    # Board label
    SettingsFrame.create_text(150, 130, fill='DarkSlateGrey', font=('Helvetica 15 bold'), justify='left',
                              text='                                            \n'
                                   'BOARD COLOR: ')


    BoardColorOptions = ["Standard", "Green", "Red", "Blue", "Yellow", "Pink"]
    BoardSelectedColorVar = tk.StringVar(root)
    BoardSelectedColorVar.set(BoardColorOptions[BoardColorVal])

    BoardColorMenu = tk.OptionMenu(SettingsFrame, BoardSelectedColorVar, *BoardColorOptions)
    BoardColorMenu.config(width=7, height=0, indicatoron=False, cursor='hand2', font=('Helvetica', 9),
                          highlightthickness=0)
    BoardColorMenu.place(relx=0.732, rely=0.298)

    # Bot1 label
    SettingsFrame.create_line(19, 161, 284, 161, width=2, fill='DarkSlateGrey')
    SettingsFrame.create_text(150, 170, fill='DarkSlateGrey', font=('Helvetica 15 bold'), justify='left',
                              text='                                            \n'
                                   'BOT 1 DIFFICULTY: ')

    SettingsFrame.create_line(25, 208, 240, 208, width=5, fill='DarkSlateGrey')  # 9*25

    for i in range(11):
        SettingsFrame.create_oval(25 - 5 + i * 21.5, 208 - 5, 25 + 5 + i * 21.5, 208 + 5, fill='DarkSlateGrey',
                                  outline='DarkSlateGrey', width=3)

    SettingsFrame.create_text(270, 208, fill='DarkSlateGrey', font=('Helvetica 10 bold'), justify='left', text='max')

    SettingsFrame.create_oval(25 - 8 + ScrollBot1Val, 208 - 8, 25 + 8 + ScrollBot1Val, 208 + 8, fill='Silver',
                              outline='DarkSlateGrey', width=3)

    # Bot2 label
    SettingsFrame.create_text(150, 230, fill='DarkSlateGrey', font=('Helvetica 15 bold'), justify='left',
                              text='                                            \n'
                                   'BOT 2 DIFFICULTY: ')

    SettingsFrame.create_line(25, 268, 240, 268, width=5, fill='DarkSlateGrey')  # 9*25
    for i in range(11):
        SettingsFrame.create_oval(25 - 5 + i * 21.5, 268 - 5, 25 + 5 + i * 21.5, 268 + 5, fill='DarkSlateGrey',
                                  outline='DarkSlateGrey', width=3)
    SettingsFrame.create_oval(25 - 8 + ScrollBot2Val, 268 - 8, 25 + 8 + ScrollBot2Val, 268 + 8, fill='Silver',
                              outline='DarkSlateGrey', width=3)

    SettingsFrame.create_text(270, 268, fill='DarkSlateGrey', font=('Helvetica 10 bold'), justify='left', text='max')

    # Backboard speed
    SettingsFrame.create_line(19, 291, 284, 291, width=2, fill='DarkSlateGrey')

    SettingsFrame.create_text(150, 300, fill='DarkSlateGrey', font=('Helvetica 15 bold'), justify='left',
                              text='                                            \n'
                                   'ANIMATION SPEED: ')

    BackBoardSpeedOptions = ["20%", "50%", "100%", "150%", "200%", "500%"]
    BackBoardSelectedSpeedVar = tk.StringVar(root)
    BackBoardSelectedSpeedVar.set(BackBoardSpeedOptions[BackBoardSpeedVal])

    BackBoardSpeedMenu = tk.OptionMenu(SettingsFrame, BackBoardSelectedSpeedVar, *BackBoardSpeedOptions)
    BackBoardSpeedMenu.config(width=7, height=0, indicatoron=False, cursor='hand2', font=('Helvetica', 9),
                              highlightthickness=0)
    BackBoardSpeedMenu.place(relx=0.732, rely=0.689)

    # Chip offset
    SettingsFrame.create_text(150, 330, fill='DarkSlateGrey', font=('Helvetica 15 bold'), justify='left',
                              text='                                            \n'
                                   'CHIP OFFSET: ')

    ChipOffsetOptions = ["None", "40%", "75%", "100%", "150%", "200%", "500%"]
    ChipOffsetSelectedVariatonVar = tk.StringVar(root)
    ChipOffsetSelectedVariatonVar.set(ChipOffsetOptions[ChipOffsetVal])

    ChipOffsetMenu = tk.OptionMenu(SettingsFrame, ChipOffsetSelectedVariatonVar, *ChipOffsetOptions)
    ChipOffsetMenu.config(width=7, height=0, indicatoron=False, cursor='hand2', font=('Helvetica', 9),
                          highlightthickness=0)
    ChipOffsetMenu.place(relx=0.732, rely=0.759)

    # Full screen
    SettingsFrame.create_line(19, 361, 284, 361, width=2, fill='DarkSlateGrey')

    # Quit game button
    QuitGameButton = tk.Button(SettingsFrame, text="Quit", font=('Helvetica 9 bold'),
                               command=SettingsQuitGameButtonPress)
    QuitGameButton.config(width=7, height=3, bg='red', fg='white')
    QuitGameButton.place(relx=0.65, rely=0.852)

    # Fullscreen button
    FullScreenButton = tk.Button(SettingsFrame, text="Full", font=('Helvetica 9 bold'),
                                 command=SettingsFullScreenButtonPress)
    FullScreenButton.config(width=7, height=3, bg='yellow', fg='black')
    FullScreenButton.place(relx=0.4, rely=0.852)

    # Accept button
    AcceptButton = tk.Button(SettingsFrame, text="Accept", font=('Helvetica 9 bold'), command=SettingsAcceptButtonPress)
    AcceptButton.config(width=7, height=3, bg='green', fg='white')
    AcceptButton.place(relx=0.15, rely=0.852)


# Redraw the bot difficulty sliders in the settings menu without losing information
def DrawBotSliders():
    # Redraw the slider for bot 1 difficulty
    SettingsFrame.create_rectangle(15,193,250,223,fill='Silver',width=0)
    SettingsFrame.create_line(25, 208, 240, 208, width=5, fill='DarkSlateGrey')  # 9*25

    for i in range(11):
        SettingsFrame.create_oval(25 - 5 + i * 21.5, 208 - 5, 25 + 5 + i * 21.5, 208 + 5, fill='DarkSlateGrey',
                                  outline='DarkSlateGrey', width=3)

    SettingsFrame.create_oval(25 - 8 + ScrollBot1Val, 208 - 8, 25 + 8 + ScrollBot1Val, 208 + 8, fill='Silver',
                              outline='DarkSlateGrey', width=3)

    # Redraw the slider for Bot 2 difficulty
    SettingsFrame.create_rectangle(15,253,250,283,fill='Silver',width=0)
    SettingsFrame.create_line(25, 268, 240, 268, width=5, fill='DarkSlateGrey')  # 9*25
    for i in range(11):
        SettingsFrame.create_oval(25 - 5 + i * 21.5, 268 - 5, 25 + 5 + i * 21.5, 268 + 5, fill='DarkSlateGrey',
                                  outline='DarkSlateGrey', width=3)
    SettingsFrame.create_oval(25 - 8 + ScrollBot2Val, 268 - 8, 25 + 8 + ScrollBot2Val, 268 + 8, fill='Silver',
                              outline='DarkSlateGrey', width=3)


# Settings clickable
def SettingsFolder():
    global SettingsTimer, SettingsAppearY, SettingsExtendY

    # Add to the counter
    SettingsTimer += 1

    # Set local variables
    SettingsDelay = 15
    StartX = 40

    # Calculate the eased-in path
    if SettingsTimer < SettingsDelay:
        pass
    elif SettingsAppearY >= StartX:
        SettingsAppearY = StartX
    else:
        SettingsAppearY = StartX - (1 - EaseZeroOne(SettingsTimer - SettingsDelay, 50)) * StartX

    # Set local color variables
    FillFrame = "DarkRed"
    FillText = "White"

    # Store mouse position
    x = LowerBar.winfo_pointerx() - LowerBar.winfo_rootx()
    y = LowerBar.winfo_pointery() - LowerBar.winfo_rooty()

    # Find if the mouse is inside the region
    if 180 < x < 320 and 0 < y < 40:
        FillFrame = "White"
        FillText = "Black"
        if SettingsExtendY <= 20:
            SettingsExtendY += 1
    elif SettingsExtendY > 0:
        SettingsExtendY -= 1

    # Draw the Settings button
    DrawRoundRectangle(LowerBar, 180, -50, 320, SettingsAppearY + SettingsExtendY, radius=25, fill=FillFrame)
    LowerBar.create_text(250, SettingsAppearY - 20 + SettingsExtendY, text=" SETTINGS", fill=FillText, font=('Helvetica 14 bold'))


# Game settings such as rotate- and undo clickable. Also includes player score widget
def GameFolders():  # Show Coordinates, Rotate, Show guides -> Show numbers, Undo, New Game. Player 1 score and Player 2 score
    global GameFolderTimer, Player1Name, Player2Name, ScorePlayer1, GameFoldersPlayerY, GameFoldersTopBarY, GameFoldersNewGameY, GameFoldersUndoY, GameFoldersGuidesY, GameFoldersRotateY
    global GameFoldersCoordsY, HistoryNumbersX, GameFoldersCurrentY, CurrentPlayer, GameFoldersCurrentYTimer, TestGameOverTimer

    # Add one to the timer
    GameFolderTimer += 1

    # Set local values
    StartPlayer = 40
    StartTopBar = 25

    # Animate folders
    if GameFoldersPlayerY >= StartPlayer:
        GameFoldersPlayerY = StartPlayer
    else:
        GameFoldersPlayerY = StartPlayer - (1 - EaseZeroOne(GameFolderTimer, 50)) * StartPlayer

    if GameFoldersTopBarY >= StartTopBar:
        GameFoldersTopBarY = StartTopBar
    else:
        GameFoldersTopBarY = StartTopBar - (1 - EaseZeroOne(GameFolderTimer, 50)) * StartTopBar

    # Save local mouse position
    x = UpperBar.winfo_pointerx() - UpperBar.winfo_rootx()
    y = UpperBar.winfo_pointery() - UpperBar.winfo_rooty()

    # New Game extend
    NewGameFrame = "White"
    NewGameText = "Black"
    if 425 < x < 500 and 50 < y < 75:
        NewGameFrame = "Black"
        NewGameText = "White"
        if GameFoldersNewGameY <= 20:
            GameFoldersNewGameY += 2
    elif GameFoldersNewGameY > 0:
        GameFoldersNewGameY -= 2

    # Undo extend
    UndoFrame = "tan"
    UndoText = "White"
    if 365 < x < 425 and 50 < y < 75:
        UndoFrame = "White"
        UndoText = "Black"
        if GameFoldersUndoY <= 20:
            GameFoldersUndoY += 2
    elif GameFoldersUndoY > 0:
        GameFoldersUndoY -= 2

    # Markers extend
    CoordsFrame = "OrangeRed"
    CoordsText = "White"
    if 0 < x < 75 and 50 < y < 75:
        CoordsFrame = "White"
        CoordsText = "Black"
        if GameFoldersCoordsY <= 20:
            GameFoldersCoordsY += 2
    elif GameFoldersCoordsY > 0:
        GameFoldersCoordsY -= 2

    # Rotate extend
    RotateFrame = "Coral"
    RotateText = "White"
    if 75 < x < 140 and 50 < y < 75:
        RotateFrame = "White"
        RotateText = "Black"
        if GameFoldersRotateY <= 20:
            GameFoldersRotateY += 2
    elif GameFoldersRotateY > 0:
        GameFoldersRotateY -= 2

    # Guides extend
    GuidesFrame = "DarkSalmon"
    GuidesText = "White"
    if 140 < x < 205 and 50 < y < 75:
        GuidesFrame = "White"
        GuidesText = "Black"
        if GameFoldersGuidesY <= 20:
            GameFoldersGuidesY += 2
    elif GameFoldersGuidesY > 0:
        GameFoldersGuidesY -= 2

    # Numbers extend
    NumbersFrame = "Red"
    NumbersText = "White"
    if GuidesEnabled:
        if HistoryNumbersX <= 65:
            HistoryNumbersX += 4
    elif HistoryNumbersX > 0:
        HistoryNumbersX -= 4

    if 205 < x < 270 and 50 < y < 75:
        NumbersFrame = "White"
        NumbersText = "Black"

    if TestGameOverTimer >= 20:
        if GameFoldersCurrentYTimer >= 40 and CurrentPlayer == 1:
            GameFoldersCurrentYTimer = 40
        elif CurrentPlayer == 1:
            GameFoldersCurrentYTimer += 1

        if GameFoldersCurrentYTimer <= 0 and CurrentPlayer == 2:
            GameFoldersCurrentYTimer = 0
        elif CurrentPlayer == 2:
            GameFoldersCurrentYTimer -= 1

        GameFoldersCurrentY = EaseZeroOne(GameFoldersCurrentYTimer, 40) * 25

    # Score Player1 score
    if CurrentPlayer == 1:
        DrawRoundRectangle(LowerBar, 0, -50, 150, GameFoldersPlayerY * 2 - StartPlayer + GameFoldersCurrentY + 3, radius=15, fill="Yellow")
    DrawRoundRectangle(LowerBar, 3, -50, 147, GameFoldersPlayerY * 2 - StartPlayer + GameFoldersCurrentY, radius=15, fill=P2Color)
    LowerBar.create_text(75, GameFoldersPlayerY * 2 - StartPlayer - 20 + GameFoldersCurrentY, text=Player2Name + ": " + str(ScorePlayer1),
                         fill="Black", font=('Helvetica 14 bold'),
                         justify='center')

    # # Score Player2 score
    if CurrentPlayer == 2:
        DrawRoundRectangle(LowerBar, 350, -50, 500, GameFoldersPlayerY * 2 - StartPlayer + (30 - GameFoldersCurrentY) + 3, radius=15,
                           fill="Yellow")
    DrawRoundRectangle(LowerBar, 353, -50, 497, GameFoldersPlayerY * 2 - StartPlayer + (30 - GameFoldersCurrentY), radius=15, fill=P1Color)
    LowerBar.create_text(425, GameFoldersPlayerY * 2 - StartPlayer - 20 + (30 - GameFoldersCurrentY),
                         text=Player1Name + ": " + str(ScorePlayer2), fill="White", font=('Helvetica 14 bold'),
                         justify='center')

    # Show numbers
    DrawRoundRectangle(UpperBar, 130 + HistoryNumbersX, 75 - GameFoldersTopBarY - GameFoldersGuidesY, 205 + HistoryNumbersX, 125, radius=10,
                       fill=NumbersFrame)
    UpperBar.create_text(167.5 + HistoryNumbersX, 87.5 - GameFoldersTopBarY - GameFoldersGuidesY, text="NUMBER", fill=NumbersText,
                         font=('Helvetica 10 bold'), justify='center')

    # Show guides
    DrawRoundRectangle(UpperBar, 130, 75 - GameFoldersTopBarY - GameFoldersGuidesY, 205, 125, radius=10, fill=GuidesFrame)
    UpperBar.create_text(167.5, 87.5 - GameFoldersTopBarY - GameFoldersGuidesY, text="GUIDES", fill=GuidesText, font=('Helvetica 10 bold'),
                         justify='center')

    # Show rotate
    DrawRoundRectangle(UpperBar, 65, 75 - GameFoldersTopBarY - GameFoldersRotateY, 140, 125, radius=10, fill=RotateFrame)
    UpperBar.create_text(102.5, 87.5 - GameFoldersTopBarY - GameFoldersRotateY, text="ROTATE", fill=RotateText, font=('Helvetica 10 bold'),
                         justify='center')

    # Show markers
    DrawRoundRectangle(UpperBar, 0, 75 - GameFoldersTopBarY - GameFoldersCoordsY, 75, 125, radius=10, fill=CoordsFrame)
    UpperBar.create_text(37.5, 87.5 - GameFoldersTopBarY - GameFoldersCoordsY, text="COORDS", fill=CoordsText, font=('Helvetica 10 bold'),
                         justify='center')

    # Undo
    DrawRoundRectangle(UpperBar, 360, 75 - GameFoldersTopBarY - GameFoldersUndoY, 435, 125, radius=10, fill=UndoFrame)
    UpperBar.create_text(397.5, 87.5 - GameFoldersTopBarY - GameFoldersUndoY, text="UNDO", fill=UndoText, font=('Helvetica 10 bold'),
                         justify='center')

    # NewGame
    DrawRoundRectangle(UpperBar, 425, 75 - GameFoldersTopBarY - GameFoldersNewGameY, 500, 125, radius=10, fill=NewGameFrame)
    UpperBar.create_text(462.5, 87.5 - GameFoldersTopBarY - GameFoldersNewGameY, text="NEW GAME", fill=NewGameText,
                         font=('Helvetica 10 bold'), justify='center')


# Moves history screen and its logic
def MovesFolder():
    global MovesFolderTimer, MovesExtendX, ExtendMovesBarEnabled, MegaArray, HistoricGameData, ScrollY, YTransform, MovesFieldY
    global MarkerBoardBase, MarkerBoard90, MarkerBoard180, MarkerBoard270, HistorySelectedIndex, HistoryMoveY, HistoryFolderDelta, HistoryFolderCappedY

    # Move the widget when activated
    if MovesFolderTimer >= 40 and ExtendMovesBarEnabled:
        MovesFolderTimer = 40

    elif ExtendMovesBarEnabled:
        MovesFolderTimer += 1

    if MovesFolderTimer <= 0 and ExtendMovesBarEnabled == False:
        MovesFolderTimer = 0
    elif ExtendMovesBarEnabled == False:
        MovesFolderTimer -= 1

    # Ease in the widget
    MovesExtendX = EaseZeroOne(MovesFolderTimer, 40) * 265

    # Mirror the triangle
    if ExtendMovesBarEnabled:
        TriangleX = 20
    else:
        TriangleX = 0

    # Draw background
    DrawRoundRectangle(MovesBar, -315 + MovesExtendX, 0, 35 + MovesExtendX, 500, radius=25, fill="#303030")
    TriangleCoordinates = [7.5 + TriangleX + MovesExtendX * 0.99, 270, 27.5 - TriangleX + MovesExtendX * 0.99, 250,
                           7.5 + TriangleX + MovesExtendX * 0.99, 230]

    MovesBar.create_rectangle(-265 + MovesExtendX, 0, MovesExtendX, 500, fill='#222222', width=1)
    MovesBar.create_rectangle(-257 + MovesExtendX, 8, MovesExtendX, 492, fill='#141414', width=1)

    # Scrollbar
    TotalSize = 100 * len(HistoricGameData)
    YTransform = HistoryMoveY + HistoryFolderDelta

    if TotalSize > 444:
        BarY = 444 * 444 / TotalSize
        HistoryFolderCappedY = BarY - 444
        Quotient = (TotalSize - 444) / HistoryFolderCappedY
        MovesFieldY = Quotient * YTransform
        Extra = (len(HistoricGameData) - 4) * 100 - 44
    else:
        BarY = 444
        YTransform = 0
        MovesFieldY = 0
        Extra = 0
        HistoryFolderCappedY = 0

    MovesBar.create_rectangle(-20 + MovesExtendX, 48, MovesExtendX, 492, fill='#222222', width=0)
    MovesBar.create_rectangle(-20 + MovesExtendX, 444 - BarY + YTransform + 48, MovesExtendX, 444 + YTransform + 48,
                              fill='#383838', width=1)  # Scroll control

    # Information widget in the scroll screen
    TextColor = "#888888"
    LineColor = "#404040"

    # Generate all the widgets and move it accordingly
    for i in range(len(HistoricGameData)):
        NewY = i * 100 + MovesFieldY - Extra
        Turn = HistoricGameData[i][0]
        ScP1 = HistoricGameData[i][1]
        ScP2 = HistoricGameData[i][2]
        if HistoricGameData[i][3] == 1:
            Player = Player1Name
        else:
            Player = Player2Name
        if HistoricGameData[i][6] == 0:
            Marker = MarkerBoardBase
        elif HistoricGameData[i][6] == 1:
            Marker = MarkerBoard270
        elif HistoricGameData[i][6] == 2:
            Marker = MarkerBoard180
        else:
            Marker = MarkerBoard90

        AddedStone = CoordinateToMarker(HistoricGameData[i][4], Marker)
        FlipArray = ["", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""]

        for j in range(len(HistoricGameData[i][5])):
            FlipArray.insert(j, CoordinateToMarker(HistoricGameData[i][5][j], Marker) + ", ")

        Flipped1 = 'Flipped:'
        Flipped2 = ''
        Flipped3 = ''
        Flipped4 = ''

        for k in range(5):
            Flipped2 += FlipArray[k]
            Flipped3 += FlipArray[k + 5]
            Flipped4 += FlipArray[k + 10]

        if i == HistorySelectedIndex:
            FrameColor = "#BBBBBB"
        else:
            FrameColor = "#222222"

        # Draw a widget
        MovesBar.create_rectangle(-257 + MovesExtendX, 48 + NewY, -21 + MovesExtendX, 148 + NewY, fill=FrameColor,
                                  width=1)  # Frame
        MovesBar.create_text(-237 + MovesExtendX, 63 + NewY, text=AddedStone, font=('Helvetica', 12, 'bold'),
                             fill=TextColor)  # New stone
        MovesBar.create_text(-136 + MovesExtendX, 63 + NewY, text=Player, font=('Helvetica', 12, 'bold'), fill=TextColor,
                             justify='center')  # Name
        MovesBar.create_text(-61 + MovesExtendX, 54 + NewY, font=('Helvetica', 12, 'bold'), fill=TextColor, justify='right',
                             text="                 \n"
                                  f"{Turn}")  # Turn
        MovesBar.create_text(-75 + MovesExtendX, 95 + NewY, font=('Helvetica', 12, 'bold'), fill=TextColor, justify='right',
                             text="P1:")
        MovesBar.create_text(-75 + MovesExtendX, 112 + NewY, font=('Helvetica', 12, 'bold'), fill=TextColor, justify='right',
                             text="P2:")
        MovesBar.create_text(-61 + MovesExtendX, 86 + NewY, font=('Helvetica', 12, 'bold'), fill=TextColor, justify='right',
                             text="                 \n"
                                  f"{ScP1}")  # Score p1
        MovesBar.create_text(-61 + MovesExtendX, 103 + NewY, font=('Helvetica', 12, 'bold'), fill=TextColor, justify='right',
                             text="                 \n"
                                  f"{ScP2}")  # Score p2
        MovesBar.create_text(-168 + MovesExtendX, 78 + NewY, font=('Helvetica', 10, 'bold'), fill=TextColor,
                             text="                                        \n"
                                  f"{Flipped1}")
        MovesBar.create_text(-168 + MovesExtendX, 93 + NewY, font=('Helvetica', 10, 'bold'), fill=TextColor,
                             text="                                        \n"
                                  f"{Flipped2}")
        MovesBar.create_text(-168 + MovesExtendX, 108 + NewY, font=('Helvetica', 10, 'bold'), fill=TextColor,
                             text="                                        \n"
                                  f"{Flipped3}")
        MovesBar.create_text(-168 + MovesExtendX, 123 + NewY, font=('Helvetica', 10, 'bold'), fill=TextColor,
                             text="                                        \n"
                                  f"{Flipped4}")

        MovesBar.create_text(-237 + MovesExtendX, 108 + NewY, text="-                     -", justify='left')
        MovesBar.create_line(-248 + MovesExtendX, 76 + NewY, -97 + MovesExtendX, 76 + NewY, fill=LineColor, width=2)
        MovesBar.create_line(-97 + MovesExtendX, 76 + NewY, -97 + MovesExtendX, 137 + NewY, fill=LineColor, width=2)

    # Draw the rest of the scroll screen covering the widget
    MovesBar.create_rectangle(-265 + MovesExtendX, 0, MovesExtendX, 48, fill='#222222', width=0)  # Filler
    MovesBar.create_rectangle(-265 + MovesExtendX, 8, MovesExtendX, 48, fill='#383838', width=0)  # TopBar
    MovesBar.create_rectangle(-265 + MovesExtendX, 8, MovesExtendX, 12, fill='#303030', width=0)  # Highlight
    MovesBar.create_text(-46 + MovesExtendX, 10, font=('Helvetica', 16, 'bold'), fill='#181818', justify='right',
                         text=f"              \n"
                              f"{GridSize}x{GridSize}", )
    MovesBar.create_text(-138 + MovesExtendX, 38, text=f"New         |      Name      |       Turn",
                         font=('Helvetica', 12, 'bold'), fill='#181818')

    # Triangle
    MovesBar.create_polygon(TriangleCoordinates, outline='#141414', fill='#222222', width=1)


# Info screen
def LaunchInfo():
    # Create pop-up screen
    InfoWindow = tk.Toplevel(root)
    InfoWindow.title("Detailed Information")
    InfoWindow.geometry("800x600")

    InfoLabel = scrolledtext.ScrolledText(InfoWindow, wrap=tk.WORD, width=40, height=10, font=("Helvetica", 12))
    InfoLabel.pack(expand=True, fill='both', padx=10, pady=10)

    # Text in the pop-up
    InfoText = """
Thanks for checking out my project!

Key Features:
- Reversi with Robust Rules: Includes comprehensive game rules for accurate game endings and handling of double turns.
- Random Starting Player: Decided by a coin flip, with smooth animations for added visual appeal.
- Customizable Board Size: Supports board dimensions up to 26x26 squares for varied gameplay experiences.
- AI Opponent: Bot AI with multiple difficulty levels based on heuristic algorithms.
- Interactive Game History: A scrollable canvas displaying move history for the current game.
- Time Travel Feature: Revisit and continue playing from any previous move in the game.
- Comprehensive UI: Displays square coordinates, possible moves, and potential stones that can be flipped.
- Game Export: Save the current game’s move history as a formatted text file.
- Undo Functionality: Undo any move, step-by-step, until no moves remain.
- Board Rotation: Rotate the board anytime using matrix transformations while maintaining coordinate integrity and consistent export data.
- Pause/Resume: The game pauses during the Game Over and New Game screens, including bot actions.
- Customizable Player Names: Set player names up to 8 characters long.
- Random Stone Offsets: Adjust or disable random stone placements for added variety in the Settings menu.
- Custom Menus: Tailored menus for Start, Settings, History, Game Over, and Double Turn screens.
- Instant Settings: Adjust options in the Settings tab with immediate effect, without interrupting gameplay.
- Smooth Animations: Experience numerous fluid animations throughout the interface for a polished user experience.

Tips & Tricks:
- Bot vs. Bot: Watch bots play against each other, with each game producing unpredictable results.
- Non-Destructive History Viewing: Click on any move in the history to explore past board configurations without affecting the current game state. Continue playing from historical positions if desired.
- Player Score Highlighting: The player whose turn it is will have their score at the bottom of the screen highlighted and extended.
- Pause on New Game: Clicking the New Game tab pauses the current game, including bot activity. You can collapse the tab using the small arrow at the bottom to resume play.
- History Canvas Controls: Collapse and expand the history canvas using the arrow button, preserving easy access to historical moves.
- Instant Settings Changes: Adjust settings like colors and random stone offsets immediately. Bot difficulty changes, however, only take effect in new games.
- Board Rotation: Rotating the board won’t disrupt the historical move data—rotations are seamlessly integrated.
- Move Preservation: Clicking on past moves in the history canvas retains future moves until a new valid move is made. However, using the Undo function erases the most recent move.
- Guide Circles: Choose to display guide circles or additional details like the number of flippable stones at each position.

Made by: Jeroen Versteegh
     """
    InfoLabel.insert(tk.END, InfoText)

    # Disable editing
    InfoLabel.config(state=tk.DISABLED)

    # Close pop-up button
    CloseInfoButton = tk.Button(InfoWindow, text="close", command=InfoWindow.destroy)
    CloseInfoButton.pack(pady=(0, 5))



"""

ANIMATION LAYERS
v
"""

# Draw the stones that don't require an animation
def DrawStaticStones():
    global DisplayBoard, canvas
    # Calculate variables
    size = 500 / GridSize
    radius = size / 2.5

    # Consider drawing a circle at each coordinate if there's a 1 or 2 at that location
    for x in range(GridSize):
        for y in range(GridSize):
            if DisplayBoard[x][y] == 1:
                DrawCircle(x * size + size / 2, y * size + size / 2, radius, radius, FillColor=P2Color, GridX=x,
                           GridY=y)
            elif DisplayBoard[x][y] == 2:
                DrawCircle(x * size + size / 2, y * size + size / 2, radius, radius, FillColor=P1Color, GridX=x,
                           GridY=y)


# Draw the circles where a move is possible
def DrawPossibleMoves():
    # Calculate the variables
    size = 500 / GridSize
    radius = size / 6

    # Draw a dot on each location that has more than 0 potential flippable stones
    for x in range(GridSize):
        for y in range(GridSize):
            if PotentialStones[x][y] > 0:
                ProperX = x * size
                ProperY = y * size
                canvas.create_oval(ProperX - radius + size / 2, ProperY - radius + size / 2,
                                   ProperX + radius + size / 2, ProperY + radius + size / 2, fill="Gray",
                                   tags="possible_moves", width=0)

                # Draw the number of flippable stones on these dots
                if NumbersEnabled:
                    FontSize = int(90 / GridSize)
                    canvas.create_text(ProperX + size / 2, ProperY + size / 2, text=PotentialStones[x][y],
                                       font=(f'Helvetica {FontSize} bold'), fill="#383838")


# Generate the animated background square
def DrawSquare():
    global DrawSquareTimer, SquareAnimationSpeedVal, SquareColor

    # deconstruct the color to rgb
    Rb, Gb, Bb = SquareColor

    # Increment the timer
    DrawSquareTimer += SquareAnimationSpeedVal

    # Reset the loop after frame 199
    if DrawSquareTimer >= 200:
        DrawSquareTimer = 0

    # For each square, calculate its color
    SquareSize = 500 / GridSize
    for col in range(GridSize):
        for row in range(GridSize):
            RectPos = (col + row) * (20 / GridSize) + DrawSquareTimer
            if (col + row) % 2:
                RectPos += 100
            RectPos = RectPos % 200
            if RectPos >= 100:
                RectPos = 100 - RectPos % 100
            r = Rb - int(RectPos)
            g = Gb - int(RectPos)
            b = Bb - int(RectPos)
            Color = RGBToHex(r, g, b)

            XStart = row * SquareSize
            LocalYStart = col * SquareSize
            XEnd = XStart + SquareSize
            YEnd = LocalYStart + SquareSize
            canvas.create_rectangle(XStart, LocalYStart, XEnd, YEnd, fill=Color)

    # Draw a blue outline on the location of the mouse
    x, y = MousePosition
    if GameStatus:
        canvas.create_rectangle(SquareSize * x, SquareSize * y, SquareSize + SquareSize * x,
                                SquareSize + SquareSize * y, outline="Blue", width=2)


# Draw the markers on the board
def DrawMarkers():
    global MarkerBoard, RotateIndex

    # Calculate variables
    Spacing = 500 / GridSize
    FontSize = 150 // GridSize

    # calculate what markers should be displayed on the screen
    for i in range(GridSize):
        TempH = MarkerBoard[0][i]
        TempV = MarkerBoard[i][0]
        if RotateIndex % 2:
            Horizontal = TempH[1]
            Vertical = TempV[0]
        else:
            Horizontal = TempH[0]
            Vertical = TempV[1]

        # Draw the markers
        canvas.create_text(Spacing * i + Spacing * 0.8, 500 - Spacing * 0.2, text=Horizontal, fill="Green",
                           font=(f'Helvetica {FontSize} bold'), justify='center')  # Horizontal
        canvas.create_text(Spacing * 0.2, Spacing * i + Spacing * 0.25, text=Vertical, fill="Green",
                           font=(f'Helvetica {FontSize} bold'), justify='center')  # Vertical


# Animate a flipping stone
def DrawStoneFlipAnimation(startx, starty):

    # Calculate variables
    size = 500 / GridSize
    Radius = size / 2.5

    # Set the starting color
    if CurrentPlayer == 1:
        color = P2Color
    else:
        color = P1Color

    # Flip the color halfway through the animation
    if FlipTimer > 10 and CurrentPlayer == 2:
        color = P2Color

    elif FlipTimer > 10:
        color = P1Color

    # Calculate the path and scale of the stone
    NewY = math.sin(FlipTimer / 6) * 40
    RadiusX = (math.sin(FlipTimer / 6 + 3.14 / 2)) * Radius
    XPos = startx * size + size / 2
    YPos = starty * size + size / 2
    XOffset, YOffset = CircleOffsets[startx][starty]
    ShadowX = XPos + XOffset + NewY / 5 + 5
    ShadowY = YPos + YOffset + NewY / 5 + 5

    #Draw the stone and the shadow
    canvas.create_oval(ShadowX - RadiusX, ShadowY - Radius, ShadowX + RadiusX, ShadowY + Radius, fill="#202020")
    DrawCircle(XPos, YPos - NewY, RadiusX, Radius, color, startx, starty)


# Animate the coin animation sequence - Function exists out of 5 distinct animated sections
def QueueCoinAnimation():
    global StoneSize, CoinFlipAnimationTimer, Angle, Bounceable, QueueCoinAnimDeltaX, QueueCoinAnimDeltaY, Bounces, CurrentPlayer, TossColor, X, Y
    global TossVelocity, Player1Name, Player2Name, FlipTimer

    # Increment the timer
    CoinFlipAnimationTimer += 2  # Animation speed

    # Set the length of each animated section
    FirstLoop = 180
    SecondLoop = FirstLoop + 90
    ThirdLoop = SecondLoop + 100
    FourthLoop = ThirdLoop + 90

    # Set the starting positions
    StartPosX = 500
    StartPosY = 250
    DropDownY = -25
    XAnim = 0
    YAnim = 0
    ZAnim = 0

    # Decide on the starting color
    if CurrentPlayer == 1:
        name = Player2Name
        ColorIn = P2Color
        ColorOut = P1Color
    else:
        name = Player1Name
        ColorIn = P1Color
        ColorOut = P2Color

    # Calculate the CoinToss path using real world physics (at twice the speed)
    if CoinFlipAnimationTimer < FirstLoop:  # First Loop. Throw and bounce of coin
        XVel = TossVelocity * math.cos(Angle)
        YVel = TossVelocity * math.sin(Angle)
        s = CoinFlipAnimationTimer / 16 + 1  # Time

        g = 9.81  # Gravitation constant
        h = 38  # Start height
        f = 0.25  # Bounce damping

        T = 2 * math.sqrt(h / g)

        if Bounces < 3:
            temp = abs(math.sin(CoinFlipAnimationTimer / 10 + 0.8))
        else:
            temp = 1

        if Bounces < 3:
            if -0.1 < temp < 0.1 and TossColor == P1Color:
                TossColor = P2Color
            elif -0.1 < temp < 0.1:
                TossColor = P1Color
        if Bounces < 4:
            Z = (f ** (s / T)) * (h - g * ((s % T) - (T / 2)) ** 2)
            QueueCoinAnimDeltaX += XVel / Bounces ** 3
            QueueCoinAnimDeltaY += YVel / Bounces ** 3

        else:
            Z = 0

        if Bounceable:
            if Z < 1:
                Bounceable = False
                Bounces += 1
        if Z > 1:
            Bounceable = True

        X = StartPosX + QueueCoinAnimDeltaX
        Y = StartPosY + QueueCoinAnimDeltaY

        TempSize = (1 - temp) * StoneSize / 2

        # Draw the stones using these transformations
        canvas.create_oval(X - Z + 5 * Z + TempSize * 1.1, Y - Z + 5 * Z, X + StoneSize + Z + 5 * Z - TempSize * 1.1,
                           Y + StoneSize + Z + 5 * Z, fill="#202020")
        canvas.create_oval(X - Z * temp + TempSize + 5, Y - Z + 5, X + StoneSize + Z * temp - TempSize + 5,
                           Y + StoneSize + Z + 5, fill="DarkSlateGray")
        canvas.create_oval(X - Z * temp + TempSize, Y - Z, X + StoneSize + Z * temp - TempSize, Y + StoneSize + Z,
                           fill=TossColor)

    elif CoinFlipAnimationTimer >= FirstLoop and CoinFlipAnimationTimer < SecondLoop:  # Second Loop. Spiral towards middle
        TZero2nd = CoinFlipAnimationTimer - FirstLoop
        duration = 90
        SpiralRadius = 400

        if TZero2nd < duration: # Use a rotational function to increment and then decrement the distance to the middle
            angle = 2 * math.pi * TZero2nd / duration
            radius = SpiralRadius * EaseZeroOneZero(TZero2nd, duration)

            DeltaDistX = (X - 250 + StoneSize / 2) * EaseZeroOne(TZero2nd, duration)
            DeltaDistY = (Y - 250 + StoneSize / 2) * EaseZeroOne(TZero2nd, duration)

            XAnim = X - DeltaDistX + radius * math.cos(angle)
            YAnim = Y - DeltaDistY + radius * math.sin(angle)

            # Set the distance to the middle of the screen
            ZAnim = EaseZeroOne(TZero2nd, duration) * 1.2 * TZero2nd

    elif CoinFlipAnimationTimer >= SecondLoop and CoinFlipAnimationTimer < ThirdLoop:  # Third loop. Gold screen menu
        TZero3th = CoinFlipAnimationTimer - SecondLoop
        if TZero3th < 40:
            DropDownY = EaseZeroOne(TZero3th, 40) * 250 - 25
            YAnim = 250 + DropDownY + 25 - StoneSize / 2 * (1 - EaseZeroOne(TZero3th, 40))
        else:
            DropDownY = 225
            YAnim = 500
        XAnim = 250 - StoneSize / 2
        ZAnim = 108

    elif CoinFlipAnimationTimer >= ThirdLoop and CoinFlipAnimationTimer < FourthLoop:  # Fourth Loop. Get rid of gold label and put stone on the board
        duration = 90
        TZero4th = CoinFlipAnimationTimer - ThirdLoop
        Ez = EaseZeroOne(TZero4th, duration)
        XOffset, YOffset = CircleOffsets[GridSize // 2 - 1][GridSize // 2]
        DropDownY = 225 - EaseZeroOne(TZero4th, duration) * 400
        XAnim = (250 - StoneSize / 2) * (1 - Ez) + (250 - (500 / GridSize) / 2 - StoneSize / 2 + XOffset) * Ez
        YAnim = 500 * (1 - Ez) + (250 + (500 / GridSize) / 2 - StoneSize / 2 + YOffset) * Ez
        ZAnim = 108 - EaseZeroOne(TZero4th, duration) * 108

        # Animate other base stones
        FlipTimer = TZero4th // 2
        size = 500 / GridSize
        radius = size / 2.5
        if 9 <= FlipTimer <= 27:
            QueueNewStoneAnimation(GridSize // 2 - 1, GridSize // 2 - 1, CurrentPlayer, offset=9)
        elif FlipTimer > 27:
            DrawCircle((GridSize / 2 - 1) * size + size / 2, (GridSize / 2 - 1) * size + size / 2, radius, radius,
                       FillColor=ColorOut, GridX=GridSize // 2 - 1, GridY=GridSize // 2 - 1)

        if 18 <= FlipTimer <= 36:
            QueueNewStoneAnimation(GridSize // 2, GridSize // 2, CurrentPlayer, offset=18)
        elif FlipTimer > 36:
            DrawCircle((GridSize / 2) * size + size / 2, (GridSize / 2) * size + size / 2, radius, radius,
                       FillColor=ColorOut, GridX=GridSize // 2, GridY=GridSize // 2)

        if 27 <= FlipTimer <= 45:
            QueueNewStoneAnimation(GridSize // 2, GridSize // 2 - 1, (CurrentPlayer + 1) % 2, offset=27)
        elif FlipTimer > 45:
            DrawCircle((GridSize / 2) * size + size / 2, (GridSize / 2 - 1) * size + size / 2, radius, radius,
                       FillColor=ColorIn, GridX=GridSize // 2, GridY=GridSize // 2 - 1)

    else:  # Animation over. Stop function
        global CoinFlipStatus, GameStatus, AllowMousePressOnCanvas
        CoinFlipStatus = False
        GameStatus = True
        AllowMousePressOnCanvas = True
        return

    if CoinFlipAnimationTimer >= FirstLoop:  # Only needed in second, third and fourth loop
        DrawRoundRectangle(canvas, 0, -50, 500, DropDownY + 25, radius=40, fill="#ebc400")
        DrawRoundRectangle(canvas, 0, -50, 500, DropDownY, radius=40, fill="Gold")
        canvas.create_text(402, DropDownY - 48, text=" begins..", fill=ColorOut, font=('Helvetica 20 bold'))
        canvas.create_text(400, DropDownY - 50, text=" begins..", fill=ColorIn, font=('Helvetica 20 bold'))
        canvas.create_text(222, DropDownY - 62, text=name, fill=ColorOut, font=('Helvetica 50 bold'))
        canvas.create_text(220, DropDownY - 64, text=name, fill=ColorIn, font=('Helvetica 50 bold'))

        # Draw the circle
        canvas.create_oval(XAnim - ZAnim + 5 + 3.7 * ZAnim, YAnim - ZAnim + 5 + 3.7 * ZAnim,
                           XAnim + StoneSize + ZAnim + 5 + 3.7 * ZAnim, YAnim + StoneSize + ZAnim + 5 + 3.7 * ZAnim,
                           fill="#202020")
        canvas.create_oval(XAnim - ZAnim + 5 + 0.1 * ZAnim, YAnim - ZAnim + 5 + 0.1 * ZAnim,
                           XAnim + StoneSize + ZAnim + 5 + 0.1 * ZAnim, YAnim + StoneSize + ZAnim + 5 + 0.1 * ZAnim,
                           fill="DarkSlateGray")
        canvas.create_oval(XAnim - ZAnim, YAnim - ZAnim, XAnim + StoneSize + ZAnim, YAnim + StoneSize + ZAnim,
                           fill=TossColor)


# Decide which stones should be flipped and which new stone should fall on the board
def QueueFlipAnimation():
    global FlipTimer, FlipStatus, DisplayBoard, FlipStone, AllowMousePressOnCanvas, SpawnStone

    # Increment the timer
    FlipTimer += 1

    # Set the variables
    x = SpawnStone[0]
    y = SpawnStone[1]

    # Decide which stones should display the flipping animation
    for i in range(len(FlipStone)):
        X = FlipStone[i][0]
        Y = FlipStone[i][1]
        DrawStoneFlipAnimation(X, Y)

    # Stop the function after 18 frames
    if FlipTimer >= 18:
        DisplayBoard = copy.deepcopy(Board)
        AllowMousePressOnCanvas = True
        FlipStatus = False

    # Parse the coordinate for the new stone
    QueueNewStoneAnimation(x, y, CurrentPlayer, offset=0)


# Function to calculate the New spawned stone path and color
def QueueNewStoneAnimation(startx, starty, Current, offset):
    global FlipTimer, CurrentPlayer

    # Set the variables
    size = 500 / GridSize
    radius = size / 2.5
    XOffset, YOffset = CircleOffsets[startx][starty]

    # Decide on the color
    if Current == 1:
        color = P1Color
    else:
        color = P2Color

    # Animation function
    FlipTimer = FlipTimer - offset
    Grow = EaseZeroOne(FlipTimer, 18)
    NewY = (1 - EaseZeroOne(FlipTimer, 18)) * 500
    X = startx * size + size / 2
    Y = starty * size + size / 2

    # Draw the stone and shadow
    canvas.create_oval(X - radius * Grow + XOffset, Y - radius * Grow + YOffset, X + radius * Grow + XOffset,
                       Y + radius * Grow + YOffset, fill="#202020")
    DrawCircle(X - NewY / 10, Y - NewY / 10 - NewY, radius + NewY / 10, radius + NewY / 10, color, startx, starty)



"""

I/O
v
"""

# Switch between full screen and windowed screen
def SettingsFullScreenButtonPress():
    global FullScreenStatus
    if FullScreenStatus:
        FullScreenStatus = False
        root.attributes('-fullscreen', False)
    else:
        FullScreenStatus = True
        root.attributes('-fullscreen', True)


# Quite the game
def SettingsQuitGameButtonPress():
    root.quit()


# Parse the settings values into the game state
def SettingsAcceptButtonPress():
    global BoardSelectedColorVar, ChipOffsetSelectedVariatonVar, BackBoardSelectedSpeedVar, P2SelectedColorVar, P1SelectedColorVar, Options
    global P1Color, P2Color, SquareColor, OffsetInfluenceVal, SquareAnimationSpeedVal, BoardColorLibrary, BotP1Difficulty, BotP2Difficulty, SettingsStatus
    global ChipOffsetVal, P1ColorVal, P2ColorVal, BoardColorVal, BackBoardSpeedVal

    P1Color = P1SelectedColorVar.get()
    P2Color = P2SelectedColorVar.get()
    OffsetInfluenceVal = ChipOffsetLibrary[ChipOffsetSelectedVariatonVar.get()]
    SquareAnimationSpeedVal = SpeedLibrary[BackBoardSelectedSpeedVar.get()]
    SquareColor = BoardColorLibrary[BoardSelectedColorVar.get()]
    BotP1Difficulty = int(ScrollBot1Val // 21.5 + 1)
    BotP2Difficulty = int(ScrollBot2Val // 21.5 + 1)
    Options = ["Random", f"{P1Color}", f"{P2Color}"]

    # Make the input values the new template values
    ChipOffsetTempList = list(ChipOffsetLibrary.values())
    ChipOffsetVal = ChipOffsetTempList.index(ChipOffsetLibrary[ChipOffsetSelectedVariatonVar.get()])

    BackBoardSpeedTempList = list(SpeedLibrary.values())
    BackBoardSpeedVal = BackBoardSpeedTempList.index(SpeedLibrary[BackBoardSelectedSpeedVar.get()])

    BoardColorTempList = list(BoardColorLibrary.values())
    BoardColorVal = BoardColorTempList.index(BoardColorLibrary[BoardSelectedColorVar.get()])

    P1ColorVal = P1ColorOptions.index(P1SelectedColorVar.get())

    P2ColorVal = P2ColorOptions.index(P2SelectedColorVar.get())

    # If StartMenu is open, then reinitialize its display between destroying and reopening it
    if StartMenuStatus:
        ShadowFrame.destroy()
        OutlineFrame.destroy()
        Frame.destroy()

        StartMenu()

    # Destroy the SettingsFrame and turn off its status
    SettingsFrame.destroy()
    SettingsStatus = False


# Click on the canvas
def CanvasClickSettings(event):
    global SettingsStatus, SettingsFrame, ScrollBot1Val, ScrollBot2Val

    # Find the mouse position
    x = int(event.x)
    y = int(event.y)

    if SettingsStatus:
        if 250 < x < 298 and 2 < y < 54: #Close the window
            SettingsFrame.destroy()
            SettingsStatus = False

        if 25 < x < 255 and 190 < y < 220: #Adjust the bot 1 difficulty slider by destroying and reopening the menu
            ScrollBot1Val = ((x - 25 + 10.5) // 21.5) * 21.5
            DrawBotSliders()

        if 25 < x < 255 and 253 < y < 283: #Adjust the bot 2 difficulty slider by destroying and reopening the menu
            ScrollBot2Val = ((x - 25 + 10.5) // 21.5) * 21.5
            DrawBotSliders()


# Parse information for the blue outline
def CanvasHover(event):
    global MousePosition
    x = int(event.x / (500 / GridSize))
    y = int(event.y / (500 / GridSize))
    MousePosition = (x, y)


# Main listener to update the game logic
def CanvasClick(event):
    global Board, MegaArray, DisplayBoard, HistoricGameData, CurrentPlayer, SelectedTurn, GameOverExtendEnabled, HistorySelectedIndex, StartPlayer
    global PotentialStones, SelectedTurn, GameStatus, StartMenuStatus, BoardSetUpStatus

    # Parse input coordinate for the game
    if AllowMousePressOnCanvas:
        x = int(event.x / (500 / GridSize))
        y = int(event.y / (500 / GridSize))
        GameLogic(x, y)

    if GameOverExtendEnabled and GameOverStatus:
        if 50 < event.x < 225 and 300 < event.y < 350:  # Restart
            Board = copy.deepcopy(MegaArray[0])
            DisplayBoard = copy.deepcopy(MegaArray[0])
            MegaArray = copy.deepcopy(MegaArray[:1])
            HistoricGameData = copy.deepcopy(HistoricGameData[:1])
            PotentialStones = copy.deepcopy(BaseBoard)
            SelectedTurn = 1
            GameOverExtendEnabled = False
            CurrentPlayer = StartPlayer
            for Y in range(GridSize):  # Update the PotentialStones array
                for X in range(GridSize):
                    CheckIfSpotIsAvailable(X, Y, CurrentPlayer)
            DrawStaticStones()

        if 275 < event.x < 450 and 300 < event.y < 350:  # New game
            GameOverExtendEnabled = False
            Board = copy.deepcopy(BaseBoard)
            DisplayBoard = copy.deepcopy(BaseBoard)
            PotentialStones = copy.deepcopy(BaseBoard)
            MegaArray = []
            HistoricGameData = []
            SelectedTurn = 1
            GameOverExtendEnabled = False
            GameStatus = False
            StartMenuStatus = True
            BoardSetUpStatus = True
            SettingsAcceptButtonPress()

        if 305 < event.x < 450 and 180 < event.y < 215:  # Export
            Export()

        if 0 < event.x < 500 and 375 < event.y < 400:  # Collapse Gameover screen
            GameOverExtendEnabled = False


# CLick on the right side bar
def HistoryClick(event):
    global ExtendMovesBarEnabled, HistoryStartY, HistoryFolderCappedY, MovesFieldY, HistorySelectedIndex, DisplayBoard, Board, PotentialStones
    global SelectedTurn, CurrentPlayer, GameOverExtendEnabled, ScorePlayer1, ScorePlayer2

    # Set the variables
    x = int(event.x)
    y = int(event.y)

    if 8 < x < 250 and 48 < y < 492 and ExtendMovesBarEnabled: #Click on the history widgets
        GameOverExtendEnabled = False
        if HistoryFolderCappedY == 0:
            HistorySelectedIndex = (y - 48) // 100
        else:
            IndexTemp = ((444 - y + 48) + MovesFieldY) / (len(HistoricGameData) * 100)
            HistorySelectedIndex = len(HistoricGameData) - int(IndexTemp * len(HistoricGameData)) - 1

        try:
            DisplayBoard = copy.deepcopy(MegaArray[HistorySelectedIndex])
            Board = copy.deepcopy(MegaArray[HistorySelectedIndex])
            ScorePlayer1 = HistoricGameData[HistorySelectedIndex][1]
            ScorePlayer2 = HistoricGameData[HistorySelectedIndex][2]
        except:
            pass
        PotentialStones = copy.deepcopy(BaseBoard)
        CurrentPlayer = HistoricGameData[HistorySelectedIndex][3] % 2 + 1

        SelectedTurn = HistoricGameData[HistorySelectedIndex][0]
        for Y in range(GridSize):  #Update the PotentialStones array
            for X in range(GridSize):
                CheckIfSpotIsAvailable(X, Y, CurrentPlayer)
        DrawStaticStones()

    if 265 < x < 300 and 0 < y < 500 and ExtendMovesBarEnabled:  #Collapse the sidebar
        ExtendMovesBarEnabled = False

    if 0 < x < 35 and 0 < y < 500 and ExtendMovesBarEnabled == False:  #Extend the sidebar
        ExtendMovesBarEnabled = True

    if 245 < x < 265 and 48 < y < 492 and ExtendMovesBarEnabled: #Scroll through the history
        HistoryStartY = event.y


# Move the history widgets when a mouse is scrolling on the scrollbar
def HistoryDrag(event):
    global HistoryStartY, HistoryFolderDelta, HistoryFolderCappedY
    if ExtendMovesBarEnabled:
        Temp = event.y - HistoryStartY
        if HistoryMoveY + Temp <= HistoryFolderCappedY:
            HistoryFolderDelta = HistoryFolderCappedY - HistoryMoveY
        elif HistoryMoveY + Temp >= 0:
            HistoryFolderDelta = 0 - HistoryMoveY
        else:
            HistoryFolderDelta = event.y - HistoryStartY


# Finalize the coordinates after releaseing the scrollbar
def HistoryRelease(event):
    global HistoryMoveY, HistoryFolderDelta
    if ExtendMovesBarEnabled:
        HistoryMoveY += HistoryFolderDelta
        HistoryFolderDelta = 0


# Use the scrollwheel or two fingers on a touchpad to scroll through the History widgets
def HistoryScroll(event):
    global HistoryMoveY, HistoryFolderCappedY
    # Save the mouse position
    x = int(event.x)
    y = int(event.y)

    # If conditions apply, then adjust the scroll value
    if 8 < x < 265 and 48 < y < 492 and ExtendMovesBarEnabled:
        Add = -1 * (event.delta / 25)
        if HistoryFolderCappedY <= HistoryMoveY <= 0:
            HistoryMoveY += Add
        if HistoryMoveY >= 0:
            HistoryMoveY = 0
        elif HistoryMoveY <= HistoryFolderCappedY:
            HistoryMoveY = HistoryFolderCappedY


# Click on the lowerbar
def LowerBarClick(event):
    global SettingsStatus

    # Save the mouse position upon clicking
    x = int(event.x)
    y = int(event.y)

    # Define the region and launch Settings if the successful
    if 180 < x < 320 and y < 40:
        Settings()
        SettingsStatus = True


# Click on the upperbar
def UpperBarClick(event):
    global MarkersEnabled, RotateEnabled, GuidesEnabled, NumbersEnabled, GameOverStatus, GameOverExtendEnabled

    # Save the mouse position when clicking
    x = int(event.x)
    y = int(event.y)

    if 425 < x < 500 and 50 < y < 75:  # New Game
        if GameStatus:
            GameOverStatus = True
            GameOverExtendEnabled = True

    if 365 < x < 425 and 50 < y < 75:  # Undo
        global Board, SelectedTurn, DisplayBoard, CurrentPlayer, PotentialStones, MegaArray, HistoricGameData
        if GameStatus and SelectedTurn > 1:
            SelectedTurn -= 1
            Board = copy.deepcopy(MegaArray[SelectedTurn - 1])
            DisplayBoard = copy.deepcopy(MegaArray[SelectedTurn - 1])
            CurrentPlayer = HistoricGameData[SelectedTurn - 1][3] % 2 + 1
            PotentialStones = copy.deepcopy(BaseBoard)
            for Y in range(GridSize):  # Update the PotentialStones array
                for X in range(GridSize):
                    CheckIfSpotIsAvailable(X, Y, CurrentPlayer)
            MegaArray = MegaArray[:SelectedTurn]
            HistoricGameData = copy.deepcopy(HistoricGameData[:SelectedTurn])
            DrawStaticStones()

    if 0 < x < 75 and 50 < y < 75:  # Markers
        if GameStatus:
            if MarkersEnabled:
                MarkersEnabled = False
            else:
                MarkersEnabled = True

    if 75 < x < 140 and 50 < y < 75:  # Rotate
        if GameStatus:
            for i in range(3):
                RotateBoard()

    if 140 < x < 205 and 50 < y < 75:  # Guides
        if GameStatus:
            if GuidesEnabled:
                GuidesEnabled = False
            else:
                GuidesEnabled = True

    if 205 < x < 270 and 50 < y < 75:  # Numbers
        if GameStatus:
            if NumbersEnabled and GuidesEnabled:
                NumbersEnabled = False
            elif GuidesEnabled:
                NumbersEnabled = True



"""

CALL START GAME FUNCTION
v
"""

# Launch the root frame
InitStartFrame()
