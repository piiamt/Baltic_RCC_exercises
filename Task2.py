import pandas as pd
CGMESfile = 'C:/Users/Piia/Documents/CODE/PYTHON/Baltic_RCC_exercises/20210325T1530Z_1D_NL_EQ_001.xml'
xmlfile = pd.read_xml(CGMESfile)
# Exercise 1
# Finding only the tags where the relevant information is present
onlyGenerators = xmlfile.dropna(subset=['GeneratingUnit.maxOperatingP'])['GeneratingUnit.maxOperatingP']
powerFactors = xmlfile.dropna(subset=['RotatingMachine.ratedPowerFactor'])['RotatingMachine.ratedPowerFactor']
generatorNames = xmlfile.dropna(subset=['RotatingMachine.ratedPowerFactor'])['IdentifiedObject.name']
print('The production unit capacities are \n',onlyGenerators,'\n totalling', sum(onlyGenerators))
print('Each generating unit\'s power factor is \n', powerFactors)
print('with the corresponding generator names being \n', generatorNames)

# Exercise 6
# For some reason the pandas dataset does not see IDs so reading the file manually:
file_manual = open(CGMESfile, 'r', encoding='utf-8')
lines = file_manual.readlines()
ConnectivityNodes = []
PowerTransformerEnds = []
PowerTransformers = []
Terminal_ConductingEquipments = []
Terminal_ConnectivityNodes = []
PowerTransformers = []
for line in lines:
    # Finding name of current element

    if '<cim:ConnectivityNode rdf:ID' in line:
        ID = line.split('"')[1]
        ConnectivityNodes.append(ID)
    if '<cim:PowerTransformerEnd.PowerTransformer rdf:' in line:
        ID = line.split('"')[1][1:]  # Removing the leading #
        PowerTransformerEnds.append(ID)
    if '<cim:PowerTransformer rdf:ID' in line:
        ID = line.split('"')[1]
        PowerTransformers.append(ID)
    if 'cim:Terminal.ConductingEquipment rdf:resource' in line:
        ID = line.split('"')[1][1:]
        Terminal_ConductingEquipments.append(ID)
    if 'cim:Terminal.ConnectivityNode rdf:resource' in line:
        ID = line.split('"')[1][1:]
        Terminal_ConnectivityNodes.append(ID)
    if 'cim:PowerTransformer rdf:ID' in line:
        ID = line.split('"')[1]
        PowerTransformers.append(ID)

# Checking that every Terminal.ConnectivityNode points to a defined ConnectivityNode
for pointer in Terminal_ConnectivityNodes:
    if pointer not in ConnectivityNodes:
        print('Mismatch found for Terminal.ConnectivityNode:', pointer)

# Checking that every PowerTransformerEnd.PowerTransformer is pointing to a Powertransformer
for pointer in PowerTransformerEnds:
    if pointer not in PowerTransformers:
        print('Mismatch found for PowerTransformerEnd:', pointer)

# Checking that every Powertransformer is pointing to a Terminal.ConductingEquipment
for pointer in PowerTransformers:
    if pointer not in Terminal_ConductingEquipments:
        print('Mismatch found for PowerTransformer:', pointer)

