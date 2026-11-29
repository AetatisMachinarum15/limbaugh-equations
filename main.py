# file:			main.py
# description:	implements a set of equations which calculates distances based on a date
# date:			11-28-26
# author:		AetatisMachinarum15
#
import argparse
import dataclasses
from datetime	import datetime, timezone, timedelta

#
# Constant definitions
#
gVelLight:			int		= 299_792_458		# m/s
gVelVoyagerScaler:	float	= 0.0000567			# scaler to convert gVelLight to gVelVoyager
gAU:				int		= 149597870700		# m

gDateVoyager:	datetime	= datetime.fromisoformat('1977-09-05T12:56:00Z')

@dataclasses.dataclass
class Step:
	date:				datetime
	lightDistance:		float
	voyagerDistance:	float
	relativeDistance:	float
	lightSeconds:		float

def PrintStep(step: Step) -> None:
	print( '* TIMEZONE         : UTC')
	print(f'* SINCE            : {gDateVoyager.strftime("%a %d %b %Y, %I:%M:%S %p")}')
	print(f'* NOW (APPROX.)    : {step.date.strftime("%a %d %b %Y, %I:%M:%S %p")}')
	print()
	print( '* LIGHT PASSING VOYAGER FROM EARTH')
	print(f'* RELATIVE TO NOW  : {(step.date - timedelta(seconds=step.lightSeconds)).strftime("%a %d %b %Y, %I:%M:%S %p")}')
	print()
	print( '* LIMBAUGH DISTANCES (FROM EARTH)')
	print(f'# ( m)             : {step.lightDistance}')
	print(f'# (km)             : {step.lightDistance / 1_000}')
	print(f'# (au)             : {step.lightDistance / gAU}')
	print( '* VOYAGER  DISTANCES (FROM EARTH) / APPROX. DUE TO GRAVITY')
	print(f'# ( m)             : {step.voyagerDistance}')
	print(f'# (km)             : {step.voyagerDistance / 1_000}')
	print(f'# (au)             : {step.voyagerDistance / gAU}')
	print( '* RELATIVE DISTANCES (FROM EACH OTHER)')
	print(f'# ( m)             : {step.relativeDistance}')
	print(f'# (km)             : {step.relativeDistance / 1_000}')
	print(f'# (au)             : {step.relativeDistance / gAU}')

def GraphStep(step: Step) -> str:
	# columns: now  light-passing  limbaugh m/km/au  voyager m/km/au  relative m/km/au
	row = ''

	row += f'"{step.date.strftime("%a %d %b %Y, %I:%M:%S %p")}",'
	row += '"' + (step.date - timedelta(seconds=step.lightSeconds)).strftime("%a %d %b %Y, %I:%M:%S %p") + '",'
	row += f'{step.lightDistance},{step.lightDistance / 1_000},{step.lightDistance / gAU},'
	row += f'{step.voyagerDistance},{step.voyagerDistance / 1_000},{step.voyagerDistance / gAU},'
	row += f'{step.relativeDistance},{step.relativeDistance / 1_000},{step.relativeDistance / gAU},\n'

	return row

def FindNearestLight(voyagerDistance):
	return voyagerDistance / gVelLight

def ExecuteStep(limDate: datetime) -> Step:
	elapsedSeconds		= abs( (limDate - gDateVoyager).total_seconds() )
	lightDistance		= elapsedSeconds * gVelLight

	if limDate < gDateVoyager:
		return Step(limDate, lightDistance, 0, 0, FindNearestLight(0))

	# this will always be approximate, due to the fact that it would be extremely difficult to properly
	# calculate Voyager's velocity changes as it left Earth & was effected by gravity in the solar system.
	voyagerDistance		= lightDistance * gVelVoyagerScaler
	return Step(limDate, lightDistance,
			 voyagerDistance, abs( lightDistance - voyagerDistance ),
			 FindNearestLight(voyagerDistance))

def main() -> int:
	parser				= argparse.ArgumentParser()
	parser.add_argument('limdate', help='UTC formatted string of a Limbaugh transmission')
	parser.add_argument('--mode', '-m', default='i', choices=['i', 'g', 'c'], help='i=single instance; g=graph of `s` steps; c=continuous')
	parser.add_argument('--steps', '-s', default=100, type=int, help='number of steps in graph mode')

	args				= parser.parse_args()

	try:
		if args.limdate == 'current':
			limDate			= datetime.now(timezone.utc)
		else:
			limDate			= datetime.fromisoformat(args.limdate)
	except ValueError:
		print(f'{args.limdate}, is not a valid UTC string')
		return 1

	if args.mode == 'i':
		step = ExecuteStep(limDate)
		PrintStep(step)
	elif args.mode == 'c':
		import subprocess
		import time
		try:
			while True:
				subprocess.call([ 'clear' ])
				limDate += timedelta(seconds=1)
				step = ExecuteStep(limDate)
				PrintStep(step)
				time.sleep(1)
		except KeyboardInterrupt:
			pass
	elif args.mode == 'g':
		with open('limbaugh.csv', 'w') as handle:
			handle.write('"Now","Light Passing Voyager","Limbaugh m","Limbaugh km","Limbaugh au",')
			handle.write('"Voyager m","Voyager km","Voyager au","Relative m","Relative km","Relative au",\n')
			for _ in range(0, args.steps):
				limDate += timedelta(seconds=1)
				step = ExecuteStep(limDate)
				handle.write(GraphStep(step))

	return 0

if __name__ == "__main__":
	import sys
	sys.exit(main())

