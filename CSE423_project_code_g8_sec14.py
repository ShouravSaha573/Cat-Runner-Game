from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18 as glutBitmapHelvetica18
import random
import time
#variables
cameraPos = ( 0 , - 620 , 300 )
firstPersonCamera = False
fovY = 90
windowW = 1000
windowH = 800
leafVillageRoadGridLength = 600
leafVillageRoadWidth = 430
leafVillageRoadFront = 620
leafVillageRoadDrawFront = 2300
leafVillageRoadBack = -520
leafVillageRoadPiece = 160
leafVillageRoadMove = 0
laneX = [- 120 , 0 , 120 ]
narutoCatLane = 1
narutoCatY = - 170
narutoCatZ = 0
isJumpInTheSky = False
JumpSkyTime = 0
isNarutoSlide = False
NarutoSlideTime = 0
RunNarutoGameStart = False
RunNarutoGameOver = False
score = 0
ichirakuMilkCount = 0
Jibon = 3
rasenGunBulletCount = 0
Cheating = False
HurtingTimeEffect = 0
painRatCloseTime = 0
painRatDistance = 210
VillageRoadSpeed = 20
HurshDifficultTime = 0
lastUpdateTime = time.time()
rasenGunBulletActive = False
rasenGunBulletLane = 1
rasenGunBulletY = 0
rasenGunBulletZ = 0
rasenGunBulletSpeed = 75
RunningObstacles = []
spawnTime = 25
spawnGap = 32
def createObject() :
    lane = random.randint( 0 , 2 )
    number = random.randint( 1 , 100 )
    if number <= 18 :
        objType = "ichirakuMilk"
    elif number <= 28 :
        objType = "rasenGun"
    elif number <= 58 :
        objType = "low"
    elif number <= 88 :
        objType = "high"
    else:
        objType = "akatsukiHuman"
    return { "type" : objType , "lane" : lane , "y" : leafVillageRoadFront + 80 }
def checkObjectCollision( obj ) :
    if obj["lane"] != narutoCatLane :
        return False
    gap = obj["y"] - narutoCatY
    if gap < -35 or gap > 45 :
        return False
    if obj["type"] == "ichirakuMilk" :
        return True
    if obj["type"] == "rasenGun" :
        return True
    if obj["type"] == "low" :
        if narutoCatZ > 45 :
            return False
        return True
    if obj["type"] == "high" :
        if isNarutoSlide :
            return False
        return True
    if obj["type"] == "akatsukiHuman" :
        return True
    return False
def startJumpInTheSky() :
    global isJumpInTheSky , JumpSkyTime , narutoCatZ
    if isJumpInTheSky :
        return
    if isNarutoSlide :
        return
    isJumpInTheSky = True
    JumpSkyTime = 20
    narutoCatZ = 160
def startNarutoSlide() :
    global isNarutoSlide , NarutoSlideTime
    if isJumpInTheSky :
        return
    if isNarutoSlide :
        return
    isNarutoSlide = True
    NarutoSlideTime = 18
def getNearestObject() :
    nearestObj = None
    nearestGap = 99999
    for obj in RunningObstacles :
        gap = obj["y"] - narutoCatY
        if gap > 30 :
            if gap < nearestGap :
                nearestGap = gap
                nearestObj = obj
    return nearestObj , nearestGap
def akatsukiHumanInLane(lane) :
    for obj in RunningObstacles :
        gap = obj["y"] - narutoCatY
        if obj["type"] == "akatsukiHuman" :
            if obj["lane"] == lane :
                if gap > 0 and gap < 650 :
                    return True
    return False
def changeToSafeLane() :
    global narutoCatLane
    if narutoCatLane == 0 :
        if not akatsukiHumanInLane(1) :
            narutoCatLane = 1
        elif not akatsukiHumanInLane(2) :
            narutoCatLane = 2
    elif narutoCatLane == 1 :
        if not akatsukiHumanInLane(0) :
            narutoCatLane = 0
        elif not akatsukiHumanInLane(2) :
            narutoCatLane = 2
    elif narutoCatLane == 2 :
        if not akatsukiHumanInLane(1) :
            narutoCatLane = 1
        elif not akatsukiHumanInLane(0) :
            narutoCatLane = 0
def shootAkatsukiHuman() :
    global rasenGunBulletCount
    global rasenGunBulletActive
    global rasenGunBulletLane , rasenGunBulletY , rasenGunBulletZ
    if rasenGunBulletCount <= 0 :
        return
    if rasenGunBulletActive:
        return
    rasenGunBulletCount -= 1
    rasenGunBulletActive = True
    rasenGunBulletLane = narutoCatLane
    rasenGunBulletY = narutoCatY + 35
    if isNarutoSlide :
        rasenGunBulletZ = narutoCatZ + 25
    else:
        rasenGunBulletZ = narutoCatZ + 65
def updateCheatMode() :
    global narutoCatLane
    if not Cheating :
        return
    if not RunNarutoGameStart :
        return
    if RunNarutoGameOver :
        return
    obj , gap = getNearestObject()
    if obj is None :
        return
    if gap > 650 :
        return
    if obj["type"] == "ichirakuMilk" or obj["type"] == "rasenGun" :
        if akatsukiHumanInLane(obj["lane"]) :
            changeToSafeLane()
        else:
            narutoCatLane = obj["lane"]
    elif obj["type"] == "low" :
        if akatsukiHumanInLane(obj["lane"]) :
            changeToSafeLane()
        else:
            narutoCatLane = obj["lane"]
        if gap < 220 :
            startJumpInTheSky()
    elif obj["type"] == "high" :
        if akatsukiHumanInLane(obj["lane"]) :
            changeToSafeLane()
        else:
            narutoCatLane = obj["lane"]
        if gap < 220 :
            startNarutoSlide()
    elif obj["type"] == "akatsukiHuman" :
        if rasenGunBulletCount > 0 and not rasenGunBulletActive :
            narutoCatLane = obj["lane"]
            shootAkatsukiHuman()
        else:
            changeToSafeLane()
def hurtNarutoCat() :
    global Jibon
    global HurtingTimeEffect , painRatCloseTime
    global RunNarutoGameOver , narutoCatZ , rasenGunBulletActive
    Jibon -= 1
    HurtingTimeEffect = 12
    painRatCloseTime = 58
    if Jibon <= 0 :
        Jibon = 0
        RunNarutoGameOver = True
        narutoCatZ = 0
        HurtingTimeEffect = 0
        rasenGunBulletActive = False
def updatePlayer() :
    global narutoCatZ
    global isJumpInTheSky , JumpSkyTime
    global isNarutoSlide , NarutoSlideTime
    global HurtingTimeEffect , painRatCloseTime , painRatDistance
    updateCheatMode()
    if isJumpInTheSky :
        narutoCatZ = 160
        JumpSkyTime -= 1
        if JumpSkyTime <= 0 :
            narutoCatZ = 0
            isJumpInTheSky = False
            JumpSkyTime = 0
    if isNarutoSlide:
        NarutoSlideTime -= 1
        if NarutoSlideTime <= 0 :
            isNarutoSlide = False
            NarutoSlideTime = 0
    if HurtingTimeEffect > 0 :
        HurtingTimeEffect -= 1
    if painRatCloseTime > 0:
        painRatCloseTime -= 1
    if painRatCloseTime > 0 :
        targetDistance = 95
    else :
        targetDistance = 210
    if painRatDistance > targetDistance :
        painRatDistance -= 4
        if painRatDistance < targetDistance :
            painRatDistance = targetDistance
    if painRatDistance < targetDistance :
        painRatDistance += 3
        if painRatDistance > targetDistance :
            painRatDistance = targetDistance
def updateObjects() :
    global RunningObstacles
    global spawnTime
    global score , ichirakuMilkCount , rasenGunBulletCount
    newList = []
    for obj in RunningObstacles :
        obj["y"] -= VillageRoadSpeed
        if checkObjectCollision( obj ) :
            if obj["type"] == "ichirakuMilk" :
                score += 10
                ichirakuMilkCount += 1
                continue
            if obj["type"] == "rasenGun" :
                rasenGunBulletCount += 1
                continue
            if obj["type"] == "low" or obj["type"] == "high" :
                if not Cheating :
                    hurtNarutoCat()
                continue
            if obj["type"] == "akatsukiHuman" :
                hurtNarutoCat()
                continue
        if obj["y"] > leafVillageRoadBack - 140 :
            newList.append( obj )
    RunningObstacles = newList
    spawnTime -= 1
    if spawnTime <= 0 :
        RunningObstacles.append( createObject() )
        spawnTime = spawnGap
def updateRasenGunBullet() :
    global rasenGunBulletActive , rasenGunBulletY , RunningObstacles
    if not rasenGunBulletActive :
        return
    oldY = rasenGunBulletY
    rasenGunBulletY += rasenGunBulletSpeed
    for i in range( len( RunningObstacles ) ) :
        obj = RunningObstacles[i]
        if obj["type"] == "akatsukiHuman" :
            if obj["lane"] == rasenGunBulletLane:
                if obj["y"] >= oldY and obj["y"] <= rasenGunBulletY + 25 :
                    RunningObstacles.pop(i)
                    rasenGunBulletActive = False
                    return
    if rasenGunBulletY > leafVillageRoadDrawFront :
        rasenGunBulletActive = False
def updateDifficulty() :
    global VillageRoadSpeed
    global HurshDifficultTime
    global spawnGap
    global leafVillageRoadMove
    HurshDifficultTime += 1
    leafVillageRoadMove += VillageRoadSpeed
    if HurshDifficultTime % 700 == 0 :
        VillageRoadSpeed += 0.2
        if spawnGap > 20 :
            spawnGap -= 2
def resetGame() :
    global narutoCatLane , narutoCatZ
    global isJumpInTheSky , JumpSkyTime
    global isNarutoSlide , NarutoSlideTime
    global RunNarutoGameStart , RunNarutoGameOver
    global score, ichirakuMilkCount , Jibon , rasenGunBulletCount , Cheating
    global HurtingTimeEffect , painRatCloseTime , painRatDistance
    global VillageRoadSpeed , HurshDifficultTime , lastUpdateTime
    global leafVillageRoadMove , RunningObstacles
    global spawnTime , spawnGap
    global rasenGunBulletActive , rasenGunBulletLane , rasenGunBulletY , rasenGunBulletZ
    global firstPersonCamera
    narutoCatLane = 1
    narutoCatZ = 0
    isJumpInTheSky = False
    JumpSkyTime = 0
    isNarutoSlide = False
    NarutoSlideTime = 0
    RunNarutoGameStart = True
    RunNarutoGameOver = False
    score = 0
    ichirakuMilkCount = 0
    Jibon = 3
    rasenGunBulletCount = 0
    Cheating = False
    HurtingTimeEffect = 0
    painRatCloseTime = 0
    painRatDistance = 210
    VillageRoadSpeed = 20
    HurshDifficultTime = 0
    lastUpdateTime = time.time()
    leafVillageRoadMove = 0
    RunningObstacles = []
    spawnTime = 25
    spawnGap = 32
    rasenGunBulletActive = False
    rasenGunBulletLane = 1
    rasenGunBulletY = 0
    rasenGunBulletZ = 0
    firstPersonCamera = False
def drawText( x , y , text , font = glutBitmapHelvetica18 ) :
    glColor3f( 1 , 1 , 1 )
    glMatrixMode( GL_PROJECTION )
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D( 0 , windowW , 0 , windowH )
    glMatrixMode( GL_MODELVIEW )
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f( x , y )
    for ch in text :
        glutBitmapCharacter( font , ord( ch ) )
    glPopMatrix()
    glMatrixMode( GL_PROJECTION )
    glPopMatrix()
    glMatrixMode( GL_MODELVIEW )
def drawCenterText( y , text ) :
    textWidth = len( text ) * 9
    x = ( windowW - textWidth ) / 2
    drawText( x , y , text )
def drawBox( x , y , z , sx , sy , sz , r , g , b ) :
    glPushMatrix()
    glColor3f( r , g , b )
    glTranslatef( x , y , z )
    glScalef( sx , sy , sz )
    glutSolidCube( 1 )
    glPopMatrix()
def drawSphere( x , y , z , radius , r , g , b ) :
    glPushMatrix()
    glColor3f( r , g , b )
    glTranslatef( x , y , z )
    gluSphere( gluNewQuadric() , radius , 10 , 10 )
    glPopMatrix()
def drawCylinder( x , y , z , radius1 , radius2 , height , r , g , b , rotAngle = 0 , ax = 0 , ay = 0 , az = 1 ) :
    glPushMatrix()
    glColor3f( r , g , b )
    glTranslatef( x , y , z )
    if rotAngle != 0 :
        glRotatef( rotAngle , ax , ay , az )
    gluCylinder( gluNewQuadric() , radius1 , radius2 , height , 10 , 10 )
    glPopMatrix()
def drawQuad( x1 , y1 , x2 , y2 , z , r , g , b ) :
    glColor3f( r , g , b )
    glBegin( GL_QUADS )
    glVertex3f( x1 , y1 , z )
    glVertex3f( x2 , y1 , z )
    glVertex3f( x2 , y2 , z )
    glVertex3f(x1, y2, z)
    glEnd()
def drawSunnyMorningSky() :
    glMatrixMode( GL_PROJECTION )
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D( 0 , windowW , 0 , windowH )
    glMatrixMode( GL_MODELVIEW )
    glPushMatrix()
    glLoadIdentity()
    glBegin( GL_QUADS )
    glColor3f( 1.0 , 0.92 , 0.62 )
    glVertex3f( 0 , 0 , 0 )
    glVertex3f( windowW , 0 , 0 )
    glColor3f( 0.58 , 0.83 , 1.0 )
    glVertex3f( windowW , windowH , 0 )
    glVertex3f( 0 , windowH , 0 )
    glEnd()
    glPopMatrix()
    glMatrixMode( GL_PROJECTION )
    glPopMatrix()
    glMatrixMode( GL_MODELVIEW )
def drawStartInstructionBox() :
    glMatrixMode( GL_PROJECTION )
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D( 0 , windowW , 0 , windowH )
    glMatrixMode( GL_MODELVIEW )
    glPushMatrix()
    glLoadIdentity()
    glColor3f( 0.90 , 0.90 , 0.90 )
    glBegin( GL_QUADS )
    glVertex3f( 245 , 315 , 0 )
    glVertex3f( 755 , 315 , 0 )
    glVertex3f( 755 , 735 , 0 )
    glVertex3f( 245 , 735 , 0 )
    glEnd()
    glColor3f( 0.02 , 0.02 , 0.02 )
    glBegin( GL_QUADS )
    glVertex3f( 255 , 325 , 0 )
    glVertex3f( 745 , 325 , 0 )
    glVertex3f( 745 , 725 , 0 )
    glVertex3f( 255 , 725 , 0 )
    glEnd()
    glColor3f( 0.10 , 0.10 , 0.10 )
    glBegin( GL_QUADS )
    glVertex3f( 255 , 665 , 0 )
    glVertex3f( 745 , 665 , 0 )
    glVertex3f( 745 , 725 , 0 )
    glVertex3f( 255 , 725 , 0 )
    glEnd()
    glColor3f( 0.08 , 0.08 , 0.08 )
    glBegin( GL_QUADS )
    glVertex3f( 255 , 325 , 0 )
    glVertex3f( 745 , 325 , 0 )
    glVertex3f( 745 , 365 , 0 )
    glVertex3f( 255 , 365 , 0 )
    glEnd()
    glPopMatrix()
    glMatrixMode( GL_PROJECTION )
    glPopMatrix()
    glMatrixMode( GL_MODELVIEW )
def drawGameOverBox() :
    glMatrixMode( GL_PROJECTION )
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D( 0 , windowW , 0 , windowH )
    glMatrixMode( GL_MODELVIEW )
    glPushMatrix()
    glLoadIdentity()
    glColor3f( 0.90 , 0.90 , 0.90 )
    glBegin( GL_QUADS )
    glVertex3f( 330 , 455 , 0 )
    glVertex3f( 670 , 455 , 0 )
    glVertex3f( 670 , 650 , 0 )
    glVertex3f( 330 , 650 , 0 )
    glEnd()
    glColor3f( 0.02 , 0.02 , 0.02 )
    glBegin( GL_QUADS )
    glVertex3f( 340 , 465 , 0 )
    glVertex3f( 660 , 465 , 0 )
    glVertex3f( 660 , 640 , 0 )
    glVertex3f( 340 , 640 , 0 )
    glEnd()
    glColor3f( 0.12 , 0.02 , 0.02 )
    glBegin( GL_QUADS )
    glVertex3f( 340 , 585 , 0 )
    glVertex3f( 660 , 585 , 0 )
    glVertex3f( 660 , 640 , 0 )
    glVertex3f( 340 , 640 , 0 )
    glEnd()
    glColor3f( 0.08 , 0.08 , 0.08 )
    glBegin( GL_QUADS )
    glVertex3f( 340 , 465 , 0 )
    glVertex3f( 660 , 465 , 0 )
    glVertex3f( 660 , 505 , 0 )
    glVertex3f( 340 , 505 , 0 )
    glEnd()
    glPopMatrix()
    glMatrixMode( GL_PROJECTION )
    glPopMatrix()
    glMatrixMode( GL_MODELVIEW )
def drawScreenDamageEffect():
    if HurtingTimeEffect <= 0 :
        return
    glMatrixMode( GL_PROJECTION )
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D( 0 , windowW , 0 , windowH )
    glMatrixMode( GL_MODELVIEW )
    glPushMatrix()
    glLoadIdentity()
    border = 25 + HurtingTimeEffect * 3
    glBegin( GL_QUADS )
    glColor3f( 0.85 , 0.05 , 0.05 )
    glVertex3f( 0 , windowH - border , 0 )
    glVertex3f( windowW , windowH - border , 0 )
    glVertex3f( windowW , windowH , 0 )
    glVertex3f( 0 , windowH , 0 )
    glColor3f( 0.65 , 0.03 , 0.03 )
    glVertex3f( 0 , 0 , 0 )
    glVertex3f( windowW , 0 , 0 )
    glVertex3f( windowW , border , 0 )
    glVertex3f( 0 , border , 0 )
    glColor3f( 0.75 , 0.04 , 0.04 )
    glVertex3f( 0 , 0 , 0 )
    glVertex3f( border , 0 , 0 )
    glVertex3f( border , windowH , 0 )
    glVertex3f( 0 , windowH , 0 )
    glColor3f( 0.75 , 0.04 , 0.04 )
    glVertex3f( windowW - border , 0 , 0 )
    glVertex3f( windowW , 0 , 0 )
    glVertex3f( windowW , windowH , 0 )
    glVertex3f( windowW - border , windowH , 0 )
    glEnd()
    glPopMatrix()
    glMatrixMode( GL_PROJECTION )
    glPopMatrix()
    glMatrixMode( GL_MODELVIEW )
def drawLeafVillageRoad() :
    startY = leafVillageRoadBack - leafVillageRoadPiece
    shift = leafVillageRoadMove % leafVillageRoadPiece
    y = startY - shift
    count = 0
    drawQuad( -900 , leafVillageRoadBack , -leafVillageRoadWidth / 2 , leafVillageRoadDrawFront , - 2 , 0.20 , 0.68 , 0.22 )
    drawQuad( leafVillageRoadWidth / 2 , leafVillageRoadBack , 900 , leafVillageRoadDrawFront , -2 , 0.20 , 0.68 , 0.22 )
    while y < leafVillageRoadDrawFront + leafVillageRoadPiece:
        if count % 2 == 0 :
            drawQuad( -leafVillageRoadWidth / 2 , y , leafVillageRoadWidth / 2 , y + leafVillageRoadPiece , 0 , 0.17 , 0.17 , 0.17 )
        else:
            drawQuad( -leafVillageRoadWidth / 2 , y , leafVillageRoadWidth / 2 , y + leafVillageRoadPiece , 0 , 0.23 , 0.23 , 0.23 )
        drawQuad( -60 , y + 30 , -50 , y + 90 , 2 , 1 , 1 , 1 )
        drawQuad( 50 , y + 30 , 60 , y + 90 , 2 , 1 , 1 , 1 )
        y += leafVillageRoadPiece
        count += 1
    leafVillageRoadSideY = ( leafVillageRoadBack + leafVillageRoadDrawFront ) / 2
    leafVillageRoadSideLength = leafVillageRoadDrawFront - leafVillageRoadBack + 300
    drawBox( -leafVillageRoadWidth / 2 - 15 , leafVillageRoadSideY , 20 , 20 , leafVillageRoadSideLength , 40 , 0.2 , 0.2 , 0.8 )
    drawBox( leafVillageRoadWidth / 2 + 15 , leafVillageRoadSideY , 20 , 20 , leafVillageRoadSideLength , 40 , 0.2 , 0.2 , 0.8 )
def drawTriangleTree( x , y , size ) :
    drawCylinder( x , y , 0 , 8 * size , 7 * size , 45 * size , 0.35 , 0.18 , 0.05 )
    drawCylinder( x , y , 35 * size , 45 * size , 2 * size , 75 * size , 0.02 , 0.45 , 0.08 )
    drawCylinder( x , y , 75 * size , 38 * size , 2 * size , 70 * size , 0.02 , 0.55 , 0.10 )
    drawCylinder( x , y , 112 * size , 30 * size , 1 * size , 60 * size , 0.05 , 0.65 , 0.15 )
def drawEnvironment():
    treeGap = 145
    treeShift = leafVillageRoadMove % treeGap
    y = -600 - treeShift
    while y <= 2300 :
        drawTriangleTree( -335 , y , 0.80 )
        drawTriangleTree( -430 , y + 45 , 0.95 )
        drawTriangleTree( -540 , y + 90 , 1.15 )
        drawTriangleTree( 335 , y + 40 , 0.80 )
        drawTriangleTree( 430 , y + 90 , 0.95 )
        drawTriangleTree( 540 , y + 140 , 1.15 )
        y += treeGap
    farTreeGap = 170
    farTreeShift = leafVillageRoadMove % farTreeGap
    y = - 650 - farTreeShift
    while y <= 2300 :
        drawTriangleTree( -650 , y , 0.75 )
        drawTriangleTree( 650 , y + 70 , 0.75 )
        y += farTreeGap
def drawIchirakuMilk(obj) :
    x = laneX[obj["lane"]]
    y = obj["y"]
    drawCylinder( x , y , 10 , 14 , 11 , 38 , 0.75 , 0.90 , 1.0 )
    drawSphere( x , y , 52 , 13 , 1 , 1 , 1 )
    drawBox( x , y , 8 , 30 , 30 , 6 , 1 , 1 , 1 )
def drawRasenGun(obj) :
    x = laneX[obj["lane"]]
    y = obj["y"]
    drawBox( x , y , 34 , 28 , 9 , 9 , 0.0 , 0.65 , 0.10 )
    drawBox( x + 18 , y , 35 , 16 , 6 , 6 , 0.0 , 0.45 , 0.08 )
    drawBox( x - 8 , y - 4 , 22 , 8 , 8 , 20 , 0.0 , 0.40 , 0.08 )
def drawLowObstacle(obj) :
    x = laneX[obj["lane"]]
    y = obj["y"]
    drawBox( x , y , 25 , 70 , 45 , 50 , 0.55 , 0.25 , 0.08 )
    drawBox( x , y , 55 , 76 , 50 , 8 , 0.40 , 0.18 , 0.05 )
def drawHighObstacle(obj) :
    x = laneX[obj["lane"]]
    y = obj["y"]
    drawBox( x , y , 95 , 92 , 20 , 18 , 0.65 , 0.65 , 0.65 )
    drawBox( x - 40 , y , 50 , 12 , 18 , 80 , 0.35 , 0.35 , 0.35 )
    drawBox( x + 40 , y , 50 , 12 , 18 , 80 , 0.35 , 0.35 , 0.35 )
def drawAkatsukiHuman(obj)  :
    x = laneX[obj["lane"]]
    y = obj["y"]
    drawBox( x - 10 , y , 15 , 9 , 12 , 30 , 0.02 , 0.02 , 0.02 )
    drawBox( x + 10 , y , 15 , 9 , 12 , 30 , 0.02 , 0.02 , 0.02 )
    drawBox( x , y , 40 , 34 , 22 , 25 , 0.75 , 0.02 , 0.02 )
    drawBox( x - 25 , y , 50 , 10 , 12 , 35 , 0.95 , 0.78 , 0.55 )
    drawBox( x + 25 , y , 50 , 10 , 12 , 35 , 0.95 , 0.78 , 0.55 )
    drawBox( x , y , 65 , 34 , 22 , 30 , 0.85 , 0.03 , 0.03 )
    drawSphere(x , y , 95 , 17 , 0.95 , 0.78 , 0.55 )
    drawBox( x , y , 112 , 26 , 18 , 10 , 0.02 , 0.02 , 0.02 )
def drawRunningObjects() :
    for obj in RunningObstacles :
        if obj["type"] == "ichirakuMilk":
            drawIchirakuMilk( obj )
        elif obj["type"] == "rasenGun" :
            drawRasenGun( obj )
        elif obj["type"] == "low" :
            drawLowObstacle( obj )
        elif obj["type"] == "high" :
            drawHighObstacle( obj )
        elif obj["type"] == "akatsukiHuman" :
            drawAkatsukiHuman( obj )
def drawNarutoCatHandRasenGun( x , y, z ) :
    drawBox( x - 35 , y + 2 , z + 47 , 24 , 8 , 8 , 0.0 , 0.65 , 0.10 )
    drawBox( x - 51 , y + 2 , z + 47 , 16 , 6 , 6 , 0.0 , 0.45 , 0.08 )
    drawBox( x - 33 , y - 4 , z + 35 , 8 , 8 , 18 , 0.0 , 0.40 , 0.08 )
def drawDeadNarutoCat() :
    x = laneX[narutoCatLane]
    y = narutoCatY
    drawBox( x , y , 13 , 70 , 55 , 18 , 0.95 , 0.55 , 0.15 )
    drawSphere( x , y + 42 , 17 , 18 , 0.95 , 0.55 , 0.15 )
    drawBox( x - 12 , y + 45 , 32 , 9 , 7 , 12 , 0.95 , 0.45 , 0.10 )
    drawBox( x + 12 , y + 45 , 32 , 9 , 7 , 12 , 0.95 , 0.45 , 0.10 )
    drawBox( x - 7 , y + 55 , 20 , 10 , 3 , 3 , 0 , 0 , 0 )
    drawBox( x + 7 , y + 55 , 20 , 10 , 3 , 3 , 0 , 0 , 0 )
    drawBox( x - 22 , y - 20 , 8 , 12 , 35 , 8 , 0.85 , 0.40 , 0.10 )
    drawBox( x + 22 , y - 20 , 8 , 12 , 35 , 8 , 0.85 , 0.40 , 0.10 )
    drawBox( x - 22 , y + 15 , 8 , 12 , 35 , 8 , 0.85 , 0.40 , 0.10 )
    drawBox( x + 22 , y + 15 , 8 , 12 , 35 , 8 , 0.85 , 0.40 , 0.10 )
    drawCylinder( x , y - 45 , 12 , 4 , 2 , 55 , 0.95 , 0.55 , 0.15 , 90 , 1 , 0 , 0 )
def drawNarutoCat() :
    if RunNarutoGameOver and Jibon <= 0 :
        drawDeadNarutoCat()
        return
    x = laneX[narutoCatLane]
    z = narutoCatZ
    if isNarutoSlide :
        bodyZ = z + 18
        bodySx = 58
        bodySy = 32
        bodySz = 22
        headZ = z + 22
        headY = narutoCatY + 35
        rasenGunZ = z - 20
    else :
        bodyZ = z + 35
        bodySx = 48
        bodySy = 32
        bodySz = 35
        headZ = z + 62
        headY = narutoCatY + 12
        rasenGunZ = z
    drawBox( x , narutoCatY , bodyZ , bodySx , bodySy , bodySz , 0.95 , 0.55 , 0.15 )
    drawSphere( x , headY , headZ , 20 , 0.95 , 0.55 , 0.15 )
    drawBox( x - 12 , headY , headZ + 18 , 10 , 8 , 15 , 0.95 , 0.45 , 0.10 )
    drawBox( x + 12 , headY , headZ + 18 , 10 , 8 , 15 , 0.95 , 0.45 , 0.10 )
    drawSphere( x - 7 , headY - 17 , headZ + 3 , 3 , 0 , 0 , 0 )
    drawSphere( x + 7 , headY - 17 , headZ + 3 , 3 , 0 , 0 , 0 )
    drawSphere( x , headY - 20 , headZ - 5 , 3 , 0.9 , 0.25 , 0.25 )
    if not isNarutoSlide :
        drawBox( x - 16 , narutoCatY - 8 , z + 12 , 9 , 12 , 24 , 0.85 , 0.40 , 0.10 )
        drawBox( x + 16 , narutoCatY - 8 , z + 12 , 9 , 12 , 24 , 0.85 , 0.40 , 0.10 )
        drawBox( x - 16 , narutoCatY + 14 , z + 12 , 9 , 12 , 24 , 0.85 , 0.40 , 0.10 )
        drawBox( x + 16 , narutoCatY + 14 , z + 12 , 9 , 12 , 24 , 0.85 , 0.40 , 0.10 )
    drawCylinder( x , narutoCatY + 25 , z + 35 , 5 , 3 , 45 , 0.95 , 0.55 , 0.15 , 65 , 1 , 0 , 0 )
    if rasenGunBulletCount > 0 :
        drawNarutoCatHandRasenGun( x , narutoCatY , rasenGunZ )
def drawPainRat() :
    painRatX = laneX[narutoCatLane]
    painRatY = narutoCatY - painRatDistance
    if RunNarutoGameOver and Jibon <= 0 :
        painRatZ = 0
        painRatSliding = False
    else :
        painRatZ = narutoCatZ
        painRatSliding = isNarutoSlide
    if painRatSliding :
        bodyZ = painRatZ + 10
        bodySx = 32
        bodySy = 20
        bodySz = 12
        headZ = painRatZ + 13
        headY = painRatY + 20
    else :
        bodyZ = painRatZ + 18
        bodySx = 30
        bodySy = 20
        bodySz = 18
        headZ = painRatZ + 30
        headY = painRatY + 15
    drawBox( painRatX , painRatY , bodyZ , bodySx , bodySy , bodySz , 0.42 , 0.42 , 0.42 )
    drawSphere( painRatX , headY , headZ, 10, 0.48, 0.48, 0.48 )
    drawSphere( painRatX , headY + 11 , headZ - 2 , 3 , 0.10 , 0.10 , 0.10 )
    drawSphere( painRatX - 4 , headY + 8 , headZ + 4 , 2 , 0 , 0 , 0 )
    drawSphere( painRatX + 4 , headY + 8 , headZ + 4 , 2 , 0 , 0 , 0 )
    drawSphere( painRatX - 7 , headY - 5 , headZ + 10 , 4 , 0.55 , 0.55 , 0.55 )
    drawSphere( painRatX + 7 , headY - 5 , headZ + 10 , 4 , 0.55 , 0.55 , 0.55 )
    if not painRatSliding :
        drawBox( painRatX - 9 , painRatY - 5 , painRatZ + 6 , 5 , 8 , 10 , 0.30 , 0.30 , 0.30 )
        drawBox( painRatX + 9 , painRatY - 5 , painRatZ + 6 , 5 , 8 , 10 , 0.30 , 0.30 , 0.30 )
    drawCylinder( painRatX , painRatY - 18 , painRatZ + 14 , 2 , 1 , 28 , 0.75 , 0.45 , 0.45 , 70 , 1 , 0 , 0 )
def drawRasenGunFlyingBullet() :
    if not rasenGunBulletActive :
        return
    x = laneX[rasenGunBulletLane]
    drawSphere( x , rasenGunBulletY , rasenGunBulletZ , 10 , 1.0 , 0.0 , 0.0 )
def drawFirstPersonRasenGunView() :
    if not firstPersonCamera :
        return
    if rasenGunBulletCount <= 0 :
        return
    if RunNarutoGameOver :
        return
    glMatrixMode( GL_PROJECTION )
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D( 0, windowW , 0 , windowH )
    glMatrixMode( GL_MODELVIEW )
    glPushMatrix()
    glLoadIdentity()
    drawBox( 165 , 95 , 0 , 85 , 25 , 8 , 0.0 , 0.65 , 0.10 )
    drawBox( 230 , 95 , 0 , 55 , 16 , 8 , 0.0 , 0.45 , 0.08 )
    drawBox( 135 , 55 , 0 , 25 , 65 , 8 , 0.0 , 0.40 , 0.08 )
    glPopMatrix()
    glMatrixMode( GL_PROJECTION )
    glPopMatrix()
    glMatrixMode( GL_MODELVIEW )
def drawShapes() :
    drawLeafVillageRoad()
    drawEnvironment()
    drawRunningObjects()
    drawRasenGunFlyingBullet()
    if firstPersonCamera and not RunNarutoGameOver:
        pass
    else :
        drawPainRat()
        drawNarutoCat()
def drawGameInfo() :
    if not RunNarutoGameStart:
        drawStartInstructionBox()
        drawCenterText( 695 , "RunningCat" )
        drawCenterText( 640 , "Press SPACE to Start" )
        drawCenterText( 600 , "A/D: Change Lane" )
        drawCenterText( 560 , "W: Jump        S: Slide" )
        drawCenterText( 520 , "C: Change Camera        V: Cheat Mode" )
        drawCenterText( 480 , "Left Mouse: Shoot if rasenGun bullet is ready" )
        drawCenterText( 435 , "Collect IchirakuMilk for score" )
        drawCenterText( 395 , "Collect green rasenGun for bullet" )
        return
    if RunNarutoGameOver:
        drawGameOverBox()
        drawCenterText( 610 , "GAME OVER" )
        drawCenterText( 545 , "Final Score: " + str( score ) )
        drawCenterText( 490 , "Press R to Restart" )
        return
    if firstPersonCamera :
        cameraText = "Camera: First Person"
    else :
        cameraText = "Camera: Third Person"
    if Cheating :
        cheatText = "Cheat: ON"
    else :
        cheatText = "Cheat: OFF"
    drawCenterText( 760 , "Score: " + str(score) + "     Jibon: " + str(Jibon) + "     Rasen Bullet: " + str( rasenGunBulletCount ) )
    drawCenterText( 730 , cameraText + "     " + cheatText )
    drawCenterText( 700 , "A/D: Lane     W: Jump     S: Slide     C: Camera     V: Cheat     Left Mouse: Shoot" )
def setupCamera() :
    global cameraPos
    glMatrixMode( GL_PROJECTION )
    glLoadIdentity()
    gluPerspective( fovY , 1.25 , 0.1 , 4000 )
    glMatrixMode( GL_MODELVIEW )
    glLoadIdentity()
    narutoCatX = laneX[ narutoCatLane ]
    if firstPersonCamera and not RunNarutoGameOver :
        eyeX = narutoCatX
        eyeY = narutoCatY + 35
        if isNarutoSlide :
            eyeZ = narutoCatZ + 45
            lookZ = narutoCatZ + 45
        else :
            eyeZ = narutoCatZ + 95
            lookZ = narutoCatZ + 85
        lookX = narutoCatX
        lookY = narutoCatY + 900
    else :
        eyeX = narutoCatX
        eyeY = narutoCatY - 440
        eyeZ = 260
        lookX = narutoCatX
        lookY = narutoCatY + 900
        lookZ = 75
    cameraPos = ( eyeX , eyeY , eyeZ )
    gluLookAt( eyeX , eyeY , eyeZ , lookX , lookY , lookZ , 0 , 0 , 1)
def keyboardListener( key , x , y) :
    global RunNarutoGameStart
    global narutoCatLane
    global firstPersonCamera
    global Cheating
    if key == b' ' :
        if not RunNarutoGameStart :
            resetGame()
        return
    if key == b'r' or key == b'R' :
        if RunNarutoGameOver :
            resetGame()
        return
    if key == b'c' or key == b'C' :
        if RunNarutoGameStart and not RunNarutoGameOver :
            firstPersonCamera = not firstPersonCamera
        return
    if key == b'v' or key == b'V' :
        if RunNarutoGameStart and not RunNarutoGameOver :
            Cheating = not Cheating
        return
    if not RunNarutoGameStart or RunNarutoGameOver :
        return
    if key == b'a' or key == b'A' :
        if narutoCatLane > 0 :
            narutoCatLane -= 1
    if key == b'd' or key == b'D' :
        if narutoCatLane < 2 :
            narutoCatLane += 1
    if key == b'w' or key == b'W' :
        startJumpInTheSky()
    if key == b's' or key == b'S' :
        startNarutoSlide()
def mouseListener( button , state , x , y ) :
    if not RunNarutoGameStart or RunNarutoGameOver :
        return
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN :
        shootAkatsukiHuman()
def specialKeyListener( key , x , y ) :
    pass
def idle() :
    global lastUpdateTime
    currentTime = time.time()
    if currentTime - lastUpdateTime >= 0.035 :
        lastUpdateTime = currentTime
        if RunNarutoGameStart and not RunNarutoGameOver :
            updatePlayer()
            updateObjects()
            updateRasenGunBullet()
            updateDifficulty()
    glutPostRedisplay()
def showScreen() :
    glClear( GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT )
    glLoadIdentity()
    glViewport( 0 , 0 , windowW , windowH )
    drawSunnyMorningSky()
    setupCamera()
    drawShapes()
    drawScreenDamageEffect()
    drawFirstPersonRasenGunView()
    drawGameInfo()
    glutSwapBuffers()
def main() :
    glutInit()
    glutInitDisplayMode( GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH )
    glutInitWindowSize( windowW , windowH )
    glutInitWindowPosition( 0 , 0 )
    wind = glutCreateWindow( b"RunningCat" )
    glutDisplayFunc( showScreen )
    glutKeyboardFunc( keyboardListener )
    glutSpecialFunc( specialKeyListener )
    glutMouseFunc( mouseListener )
    glutIdleFunc( idle )
    glutMainLoop()
if __name__ == "__main__" :
    main()