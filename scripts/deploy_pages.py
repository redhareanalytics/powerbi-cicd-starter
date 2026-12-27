#!/usr/bin/env python3
"""Publish only a report's pages, and leave its semantic model alone. Same arguments and settings as deploy_report.py.

Publishing a model clears its cloud connection, and only the model's owner can put that back. So when nothing in the model
changed, the pages go out by themselves and every connection stays. The model has to be in the workspace already.
"""

import deploy_report

deploy_report.ITEM_TYPES = ["Report"]

if __name__ == "__main__":
    print("Only pages changed: the models and their connections stay as they are.")
    deploy_report.main()
