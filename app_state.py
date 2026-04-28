#!/usr/bin/env python3
# -*- coding: utf-8 -*-

_data_loader = None

def get_data_loader():
    return _data_loader

def set_data_loader(loader):
    global _data_loader
    _data_loader = loader
