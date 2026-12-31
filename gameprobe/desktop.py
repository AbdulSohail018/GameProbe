"""Drive permitted offline UI sessions with explicit operator calibration."""
import json
import time
from pathlib import Path
from .functional import match_state

def execute_steps(plan, output):
    import pyautogui as gui
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    gui.FAILSAFE = True
    results = []
    for index, step in enumerate(plan):
        action = step['action']
        seconds = float(step.get('seconds', .25))
        if not 0 <= seconds <= 30:
            raise ValueError('Step duration must be between zero and 30 seconds')
        if action == 'press':
            gui.press(step['key'])
        elif action == 'hold':
            gui.keyDown(step['key'])
            try:
                time.sleep(seconds)
            finally:
                gui.keyUp(step['key'])
        elif action == 'click':
            gui.click(int(step['x']),int(step['y']))
        elif action == 'wait':
            time.sleep(seconds)
        elif action == 'assert_image':
            image = output / f'step-{index:03}.png'
            gui.screenshot().save(image)
            result = match_state(image, step['template'],step.get('threshold',.90),step.get('region'))
            results.append({'step':index,**result})
            if result['status'] != 'PASS':
                break
        else:
            raise ValueError(f'Unsupported action: {action}')
    status = next((x['status'] for x in results if x['status'] != 'PASS'),
                  'PASS' if results else 'INCONCLUSIVE')
    report = {'status':status,'assertions':results}
    (output/'functional.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
