#include "objects.h"
#include <iostream>
#include <memory>
#include <string>
#include <typeinfo>
#include <utility>

Desc* TryDesc(Base* object) {
    return dynamic_cast<Desc*>(object);
}

namespace passing {
void func1(Base obj) {
    std::cout << "func1(Base): copied/sliced #" << obj.id() << '\n';
    obj.virtual_method();
    std::cout << "dynamic_cast<Desc*>(&obj): "
              << (dynamic_cast<Desc*>(&obj) != nullptr) << '\n';
}
void func2(Base* obj) {
    std::cout << "func2(Base*): no copy\n";
    if (!obj) { std::cout << "null pointer accepted\n"; return; }
    obj->virtual_method();
    if (auto derived = dynamic_cast<Desc*>(obj)) derived->derived_only();
}
void func3(Base& obj) {
    std::cout << "func3(Base&): no copy, non-null reference\n";
    obj.virtual_method();
    if (auto derived = dynamic_cast<Desc*>(&obj)) derived->derived_only();
}
} // namespace passing

namespace returning {
Base func1() {
    std::cout << "func1: local -> value (NRVO/copy)\n";
    Base local;
    return local;
}
// func2/func3 находятся в unsafe_returns.cpp: это ошибочные примеры,
// исключённые из обычной сборки, чтобы не выполнять undefined behavior.
Base func4() {
    std::cout << "func4: new -> value, delete original before return\n";
    Base* dynamic = new Base;
    Base copy(*dynamic);
    delete dynamic;
    return copy;
}
Base* func5() {
    std::cout << "func5: new -> pointer, caller owns\n";
    return new Base;
}
Base& func6() {
    std::cout << "func6: new -> reference, caller must delete &result\n";
    return *new Base;
}
} // namespace returning

void VirtualDemo() {
    std::cout << "\n=== 1. Virtual and nonvirtual methods ===\n";
    Desc object;
    Base* base = &object;
    Desc* derived = &object;
    base->nonvirtual();
    derived->nonvirtual();
    base->virtual_method();
    derived->virtual_method();
    object.call_nonvirtual();
    object.call_virtual();
    object.Base::virtual_method(); // Явно выбираем базовую реализацию.
    Base plain;
    plain.virtual_method();
    DeepDesc deep;
    deep.virtual_method(); // Унаследованная реализация Desc.
    std::cout << "Delete Desc through Base*: derived destructor first\n";
    Base* owned = new Desc;
    delete owned;
    std::cout << "A constructor cannot be virtual in C++.\n";
}

void TypesDemo() {
    std::cout << "\n=== 2. classname, isA, safe casts ===\n";
    Base plain;
    DeepDesc deep;
    Base* object = &deep;
    std::cout << "classname=" << object->classname() << '\n';
    std::cout << "classname == Desc: " << (object->classname() == "Desc") << '\n';
    std::cout << "isA Desc: " << object->isA("Desc")
              << ", isA Base: " << object->isA("Base") << '\n';
    if (object->isA("Desc")) {
        // Корректно при честной реализации isA в этой иерархии.
        static_cast<Desc*>(object)->derived_only();
    }
    if (auto result = dynamic_cast<Desc*>(object)) result->derived_only();
    std::cout << "dynamic_cast plain Base -> Desc*: "
              << (TryDesc(&plain) != nullptr) << '\n';
    try {
        (void)dynamic_cast<Desc&>(plain);
    } catch (const std::bad_cast&) {
        std::cout << "dynamic_cast reference: std::bad_cast caught\n";
    }
    // Desc* bad = static_cast<Desc*>(&plain); // Компилируется, но тип неверен.
    // bad->derived_only(); // Использование такого указателя недопустимо.
    std::cout << "Unchecked static_cast is unsafe; rejected by isA: "
              << !plain.isA("Desc") << '\n';
}

void PassingDemo() {
    std::cout << "\n=== 3. Constructors and function parameters ===\n";
    Base base;
    Base pointer_copy(&base);
    Base reference_copy(base);
    Desc derived;
    Desc pointer_derived(&derived);
    Desc reference_derived(derived);
    std::cout << "Passing Base to all three functions:\n";
    passing::func1(base);
    passing::func2(&base);
    passing::func3(base);
    std::cout << "Passing Desc to all three functions:\n";
    passing::func1(derived);
    passing::func2(&derived);
    passing::func3(derived);
    passing::func2(nullptr);
}

void ReturningDemo() {
    std::cout << "\n=== 4. Six return variants ===\n";
    Base value = returning::func1();
    std::cout << "func1 result alive #" << value.id() << '\n';
    std::cout << "func2: Base* to local -> DANGLING, not called\n";
    std::cout << "func3: Base& to local -> DANGLING, not called\n";
    Base copied = returning::func4();
    std::cout << "func4 result alive #" << copied.id() << '\n';
    Base* pointer = returning::func5();
    pointer->virtual_method();
    delete pointer;
    Base& reference = returning::func6();
    reference.virtual_method();
    delete &reference; // Можно, потому что func6 создала объект именно через new.
    std::cout << "func5/func6 owners released; no dangling value is accessed\n";
}

std::unique_ptr<Base> MakeUnique() {
    std::cout << "MakeUnique: return ownership\n";
    return std::make_unique<Desc>();
}
void ObserveUnique(const std::unique_ptr<Base>& pointer) {
    std::cout << "ObserveUnique: borrow by const reference\n";
    pointer->virtual_method();
}
void ConsumeUnique(std::unique_ptr<Base> pointer) {
    std::cout << "ConsumeUnique: owns until function exit\n";
    pointer->virtual_method();
}
std::shared_ptr<Base> MakeShared() {
    return std::make_shared<Desc>();
}
void Share(std::shared_ptr<Base> pointer) {
    std::cout << "Share: use_count=" << pointer.use_count() << '\n';
    pointer->virtual_method();
}

void SmartDemo() {
    std::cout << "\n=== 5. unique_ptr, shared_ptr, weak_ptr ===\n";
    {
        Base local;
        auto unique = MakeUnique();
        ObserveUnique(unique);
        auto moved = std::move(unique);
        std::cout << "after move source empty: " << !unique << '\n';
        ConsumeUnique(std::move(moved));
        std::cout << "consumed object gone; local still alive #" << local.id() << '\n';
        std::unique_ptr<Base> explicit_new(new Base);
        explicit_new.reset(); // Освобождение до выхода из блока.
        std::cout << "unique reset before scope exit\n";
    }
    std::weak_ptr<Base> observer;
    {
        auto shared = MakeShared();
        observer = shared;
        {
            auto copy = shared;
            Share(copy);
            shared.reset();
            std::cout << "first owner reset, object alive: " << !observer.expired() << '\n';
        }
        std::cout << "last owner gone, weak expired: " << observer.expired() << '\n';
    }
    std::cout << "weak_ptr observes; it does not prolong lifetime\n";
}

int main(int argc, char* argv[]) {
    std::cout << std::boolalpha;
    const std::string section = argc > 1 ? argv[1] : "all";
    if (argc > 2 || (section != "all" && section != "virtual" && section != "types"
        && section != "passing" && section != "returning" && section != "smart")) {
        std::cerr << "Usage: lab5 [all|virtual|types|passing|returning|smart]\n";
        return 2;
    }
    if (section == "all" || section == "virtual") VirtualDemo();
    if (section == "all" || section == "types") TypesDemo();
    if (section == "all" || section == "passing") PassingDemo();
    if (section == "all" || section == "returning") ReturningDemo();
    if (section == "all" || section == "smart") SmartDemo();
    std::cout << "\nLive objects at exit: " << Base::live() << '\n';
    return Base::live() == 0 ? 0 : 1;
}
