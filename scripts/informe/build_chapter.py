from report_builder import Report,ROOT
import chapter_connectivity,chapter_database,chapter_source
import json

report=Report()
chapter_connectivity.build(report)
chapter_database.build(report)
chapter_source.build(report)
report.save()
