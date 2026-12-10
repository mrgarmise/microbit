"""Generate the Work-side contract fixtures from the shared design constants."""
import json
from pathlib import Path
from parameters import GRAY, SEAT_TIME_S, lift
ROOT=Path(__file__).resolve().parents[1]

def trace(source,target):
    stages=[(source+i)%4 for i in range(1,(target-source)%4+1)]
    marks=[{"t_s":0,"state":"TRANSITIONING","phase":"park","mouth":0,"eyes":[0,0,0]}] if stages else []
    for i,stage in enumerate(stages):
        start=.45+i*SEAT_TIME_S
        for degrees in (0,3,10,20,31,45,59,70,80,87,90):
            marks.append({"t_s":round(start+SEAT_TIME_S*degrees/90,3),"state":"TRANSITIONING",
                          "step":i+1,"angle_deg":degrees,"departing_mm":round(lift(degrees),3),
                          "arriving_mm":round(lift(degrees-90),3),
                          "gray":GRAY[stage] if degrees==90 else None})
    marks.append({"t_s":round(.45+len(stages)*SEAT_TIME_S,3) if stages else 0,
                  "state":"READY","stage":target,"event":"done"})
    return {"source":source,"target":target,"verified_sequence":stages,"events":marks}

def main():
    traces=[trace(a,b) for a in range(4) for b in range(4)]
    assert len(traces)==16 and trace(3,0)['verified_sequence']==[0]
    assert trace(2,1)['verified_sequence']==[3,0,1]
    for item in traces:
        assert item['events'][-1]['stage']==item['target']
        assert all(a['t_s']<=b['t_s'] for a,b in zip(item['events'],item['events'][1:]))
    failures=[
      {"event":"reset","state":"UNHOMED","stage":None,"armed":False},
      {"event":"home_valid_gray_00","states":["UNHOMED","HOMING","READY"],"stage":0},
      {"event":"wrong_index","states":["TRANSITIONING","FAULT"],"stage":None,"armed":False},
      {"event":"stop","states":["TRANSITIONING","STOPPED"],"stage":None,"armed":False},
      {"event":"reset_fault","states":["FAULT","UNHOMED"],"stage":None,"armed":False},
    ]
    (ROOT/'interface/motion_traces.json').write_text(json.dumps({
       "schema_version":"1.0.0","timing_mode":"simulated","traces":traces,"safety_examples":failures},
       indent=2)+'\n')

if __name__=='__main__':
    main()
