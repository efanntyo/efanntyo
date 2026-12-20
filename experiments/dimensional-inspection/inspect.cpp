// Original synthetic portfolio work. SPDX-License-Identifier: MIT
#include <algorithm>
#include <charconv>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>

namespace {
// P2 subset: <= 1M pixels, binary samples, no segmentation/denoising.
std::string token(std::istream& in) {
    std::string value;
    while (in >> value) {
        if (value[0] == '#') {
            in.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            continue;
        }
        if (value.size() > 64) throw std::runtime_error("invalid token");
        return value;
    }
    throw std::runtime_error("missing token");
}
int integer(const std::string& value) {
    int result = 0;
    const auto [end, error] = std::from_chars(value.data(), value.data()+value.size(), result);
    if (error != std::errc{} || end != value.data()+value.size())
        throw std::runtime_error("invalid integer");
    return result;
}
double positive(const char* input, bool allow_zero = false) {
    const std::string value(input);
    std::size_t used = 0;
    const double result = std::stod(value, &used);
    if (used != value.size() || !std::isfinite(result) || result < 0 ||
        (!allow_zero && result == 0)) throw std::runtime_error("invalid measurement parameter");
    return result;
}
}
int main(int argc, char** argv) {
    try {
        if (argc != 6) throw std::runtime_error("usage: inspect image.pgm mm_per_pixel expected_x_mm expected_y_mm tolerance_mm");
        const double pitch = positive(argv[2]);
        const double expected_x = positive(argv[3]);
        const double expected_y = positive(argv[4]);
        const double tolerance = positive(argv[5], true);
        const std::filesystem::path path(argv[1]);
        if (!std::filesystem::is_regular_file(path) || std::filesystem::file_size(path) > 8*1024*1024)
            throw std::runtime_error("expected regular image file <= 8 MiB");
        std::ifstream in(path);
        if (!in || token(in) != "P2") throw std::runtime_error("expected P2 image");
        const int width = integer(token(in)), height = integer(token(in));
        if (width < 3 || height < 3 || width > 1000 || height > 1000)
            throw std::runtime_error("dimensions must be 3..1000");
        if (integer(token(in)) != 1) throw std::runtime_error("expected binary maxval 1");
        int left = width, right = -1, top = height, bottom = -1, count = 0;
        for (int y=0; y<height; ++y) for (int x=0; x<width; ++x) {
            const int pixel = integer(token(in));
            if (pixel != 0 && pixel != 1) throw std::runtime_error("non-binary pixel");
            if (pixel == 1) {
                left = std::min(left,x); right = std::max(right,x);
                top = std::min(top,y); bottom = std::max(bottom,y); ++count;
            }
        }
        // Only comments/whitespace may follow the exact raster.
        std::string extra;
        while (in >> extra) {
            if (extra[0] != '#') throw std::runtime_error("extra raster data");
            in.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
        }
        if (count == 0) throw std::runtime_error("empty foreground");
        if (left == 0 || top == 0 || right == width-1 || bottom == height-1)
            throw std::runtime_error("foreground touches border");
        if (count != (right-left+1)*(bottom-top+1))
            throw std::runtime_error("foreground must be one filled axis-aligned rectangle");
        const int x_pixels = right-left+1, y_pixels = bottom-top+1;
        const double x_mm = x_pixels*pitch, y_mm = y_pixels*pitch;
        if (!std::isfinite(x_mm) || !std::isfinite(y_mm) || x_mm == 0 || y_mm == 0)
            throw std::runtime_error("unrepresentable dimensions");
        const bool pass = std::abs(x_mm-expected_x) <= tolerance &&
                          std::abs(y_mm-expected_y) <= tolerance;
        std::cout << std::setprecision(17)
            << "{\"x_pixels\":" << x_pixels << ",\"y_pixels\":" << y_pixels
            << ",\"x_mm\":" << x_mm << ",\"y_mm\":" << y_mm
            << ",\"within_tolerance\":" << (pass ? "true" : "false") << "}\n";
        return pass ? 0 : 1;
    } catch (const std::exception&) {
        std::cerr << "Invalid input or unsupported silhouette\n";
        return 2;
    }
}
