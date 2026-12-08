// SPDX-License-Identifier: GPL-2.0-or-later
// Copyright (C) 2026 MarlonXFurry

#pragma once

#include "link_backend.hpp"

#include <memory>

namespace linkbridge {

std::unique_ptr<LinkBackend> createAbletonBackend(double initialTempo, bool startStopSync);

const char* abletonSdkDescription();

}
