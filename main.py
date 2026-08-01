import multiprocessing as mp 
import sys 
import signal
from video_handler import extract_frames
from audio_handler import extract_audio
from expression_analyser import analyse_expression
from Scribe import transcribe
from report_gen import generate_report 


def pipe_exec(video_path):
    '''
    Flow of data:

    [Video] --> extract_frames --> (frame_pipe) --> analyse_expression --> (expression_result_pipe)
    [Video] --> extract_audio  --> (audio_pipe)  --> transcribe --> (transcript_result_pipe)
    [expression_result_pipe] + [transcript_result_pipe] --> generate_report

    '''
    
    frame_pipe_recv, frame_pipe_send = mp.Pipe(duplex=False)
    audio_pipe_recv, audio_pipe_send = mp.Pipe(duplex=False)
    expression_result_recv, expression_result_send = mp.Pipe(duplex=False)
    transcript_result_recv, transcript_result_send = mp.Pipe(duplex=False)   

    frame_proc = mp.Process(target=extract_frames, args=(frame_pipe_send, video_path))    
    audio_proc = mp.Process(target=extract_audio, args=(video_path, audio_pipe_send))

    expression_proc = mp.Process(target=analyse_expression, args=(frame_pipe_recv, expression_result_send))
    transcription_proc = mp.Process(target=transcribe, args=(audio_pipe_recv, transcript_result_send))

    report_proc = mp.Process(target=generate_report, args=(expression_result_recv, transcript_result_recv))

    processes = [frame_proc, audio_proc, expression_proc, transcription_proc, report_proc]

    for p in processes:
        p.start()

    for p in processes:
        p.join()

if __name__ == "__main__":   
    if len(sys.argv) < 2:
        print("Usage: python main.py <video_path>")
        sys.exit(1)

    video_path = sys.argv[1]
    pipe_exec(video_path)   


