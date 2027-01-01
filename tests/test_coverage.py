from gameprobe.coverage import evaluate,kart_rows
def test_unobserved_cases_are_not_passed():
    report=evaluate('',{'status':'PASS'},{'connection_status':'PASS'})
    assert len(report)==20
    assert report['FT-018']['status']=='PASS'
    assert report['FT-003']['status']=='NOT_RUN'
    assert report['FT-017']['status']=='INCONCLUSIVE'
def test_native_progression():
    log='profile: name start_position end_position time average_speed top_speed skid_time rescue_time rescue_count brake_count explosion_time explosion_count bonus_count banana_count small_nitro_count large_nitro_count bubblegum_count\nprofile: tux 1 2 10 5 8 0 0 0 1 0 0 2 0 0 0 0\nprofile: puffy Skidding 2 1 9 6 8 0 0 0 1 0 0 3 0 0 0 0\nprofile: min 9'
    assert len(kart_rows(log))==2
    assert evaluate(log,{'status':'PASS'}, {})['FT-017']['status']=='PASS'

def test_real_schema_extra_offtrack_counter():
    log='profile: name start_position end_position time average_speed top_speed skid_time rescue_time rescue_count brake_count explosion_time explosion_count bonus_count banana_count small_nitro_count large_nitro_count bubblegum_count\nprofile: puffy Skidding 1 2 54.9329 16.0169 22.4972 0 0 0 0 9.30633e+06 1 3 0 1 0 0 58\nprofile: min 52.9'
    assert kart_rows(log)[0] == {'kart':'puffy Skidding','start':1,'finish':2,'time':54.9329,'avg_speed':16.0169,'top_speed':22.4972,'bonus_count':3}
