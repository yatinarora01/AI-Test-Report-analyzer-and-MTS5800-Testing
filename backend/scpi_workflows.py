import time

COMMON = [
    "*REM VISIBLE FULL",
    "*IDN?",
    ":SESS:CRE",
    ":SESS:STAR",
]

def traffic_block():
    return [
        ":OUTPUT:OPTIC ON",
        ":SOURCE:MAC:ETH:PAYLOAD BERT",
        ":SOURCE:MAC:ETH:PAYLOAD?",
        ":SOURCE:MAC:TRAFFIC ON",
        ":ABOR",
        ":INIT",
    ]

WORKFLOWS = {

    "Direct Tests": {

        "10G Direct Traffic Test": COMMON + [
            ":SYST:APPL:LAUNch TermEth10GL2Traffic 2",
            ":SYST:APPL:SEL TermEth10GL2Traffic_102",
        ] + traffic_block() + [
            ":SENSE:TEST:ENABLE OFF"
        ],

        "100G Direct Traffic Test": COMMON + [
            ":SYST:APPL:LAUNch TermEth100GL2Traffic 1",
            ":SYST:APPL:SEL TermEth100GL2Traffic_101",
        ] + traffic_block() + [
            ":SENSE:TEST:ENABLE OFF"
        ],
    },

    "Timed Tests": {

        "10G Timed Traffic Test": COMMON + [
            ":SYST:APPL:LAUNch TermEth10GL2Traffic 2",
            ":SYST:APPL:SEL TermEth10GL2Traffic_102",
        ] + traffic_block() + [
            ":SENSE:TEST:ENABLE ON",
            ":SENSE:TEST:DURATION 100MIN"
        ],

        "100G Timed Traffic Test": COMMON + [
            ":SYST:APPL:LAUNch TermEth100GL2Traffic 1",
            ":SYST:APPL:SEL TermEth100GL2Traffic_101",
        ] + traffic_block() + [
            ":SENSE:TEST:ENABLE ON",
            ":SENSE:TEST:DURATION 100MIN"
        ],
    },

    "System Controls": {
        "Exit Application": [":EXIT"],
        "Reboot Device": [":SYST:REB"]
    }
}

