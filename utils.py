
import cv2 as cv 

# function to rescale frames
def rescale(frame, width=640, height=360):
    '''
    function to resize video frames to a specific width and height.

    args:
        frame (np.dataarray)
        width
        height

        Returns:
            np.dataarray(resized frame)
    '''
    return cv.resize(frame, (width, height), interpolation=cv.INTER_AREA) # resize frame without creating artifacts.


